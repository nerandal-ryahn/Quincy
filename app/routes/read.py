"""Halaman karya yang bisa dibuka semua orang, termasuk Guest: detail komik, baca bab, ilustrasi."""

from datetime import datetime, timezone

from flask import Blueprint, abort, g, render_template, request, url_for

from app.models import Chapter, Comic, Comment, Illustration, Like, db

bp = Blueprint("read", __name__)

COMMENTS_PER_PAGE = 20  # business-rules.md bagian 5


@bp.route("/comics/<comic_id>")
def comic_detail(comic_id):
    # Kalau ID-nya milik ilustrasi, get_or_404(Comic, ...) juga 404 karena jenisnya beda.
    comic = db.get_or_404(Comic, comic_id)
    return render_work(comic)


@bp.route("/comics/<comic_id>/chapters/<int:chapter_number>")
def read_chapter(comic_id, chapter_number):
    comic = db.get_or_404(Comic, comic_id)
    return render_chapter(get_chapter_or_404(comic, chapter_number))


@bp.route("/illustrations/<illustration_id>")
def illustration_detail(illustration_id):
    illustration = db.get_or_404(Illustration, illustration_id)
    return render_work(illustration)


# ---------- Bantuan yang juga dipakai route Like/Comment ----------


@bp.app_template_global()
def work_url(work, **params):
    """URL halaman karya (komik atau ilustrasi). Bisa dipakai di Python dan di template."""
    if work.type == "comic":
        return url_for("read.comic_detail", comic_id=work.id, **params)
    return url_for("read.illustration_detail", illustration_id=work.id, **params)


def get_chapter_or_404(comic, chapter_number):
    chapter = Chapter.query.filter_by(comic_id=comic.id, chapter_number=chapter_number).first()
    if chapter is None:
        abort(404)
    return chapter


def paginate_comments(query):
    """Comment terbaru dulu, 20 per halaman. Nomor halaman dari ?comments_page=."""
    return query.order_by(Comment.created_at.desc()).paginate(
        page=request.args.get("comments_page", 1, type=int), per_page=COMMENTS_PER_PAGE, error_out=False
    )


def render_work(work, comment_text="", comment_error=None, retry=False):
    """Tampilkan halaman karya beserta Like dan Comment.

    Dipakai juga oleh route Comment saat gagal, supaya isi Comment yang sudah diketik tidak hilang.
    """
    liked = (
        g.user is not None
        and Like.query.filter_by(work_id=work.id, user_id=g.user.id).first() is not None
    )
    # Hanya Comment untuk karya; Comment bab tampil di halaman babnya sendiri.
    comments = paginate_comments(Comment.query.filter_by(work_id=work.id, chapter_id=None))
    template = "read/comic.html" if work.type == "comic" else "read/illustration.html"
    return render_template(
        template,
        work=work,
        liked=liked,
        comments=comments,
        comment_action=url_for("interactions.add_comment", work_id=work.id),
        comment_text=comment_text,
        comment_error=comment_error,
        retry=retry,
    )


def render_chapter(chapter, comment_text="", comment_error=None, retry=False):
    """Halaman baca bab beserta Comment bab itu. Sama seperti render_work, dipakai juga saat Comment gagal."""
    comic = chapter.comic
    # comic.chapters sudah urut nomor bab, jadi tetangganya ada di indeks sebelum/sesudah.
    index = comic.chapters.index(chapter)
    previous_chapter = comic.chapters[index - 1] if index > 0 else None
    next_chapter = comic.chapters[index + 1] if index + 1 < len(comic.chapters) else None
    return render_template(
        "read/chapter.html",
        comic=comic,
        chapter=chapter,
        previous_chapter=previous_chapter,
        next_chapter=next_chapter,
        comments=paginate_comments(Comment.query.filter_by(chapter_id=chapter.id)),
        comment_action=url_for(
            "interactions.add_chapter_comment", comic_id=comic.id, chapter_number=chapter.chapter_number
        ),
        comment_text=comment_text,
        comment_error=comment_error,
        retry=retry,
    )


def chapter_url(chapter, **params):
    return url_for("read.read_chapter", comic_id=chapter.comic_id, chapter_number=chapter.chapter_number, **params)


@bp.app_template_filter("time_ago")
def time_ago(moment):
    """Contoh: "baru saja", "5 menit lalu", "2 jam lalu". Lebih dari seminggu -> tanggal."""
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)  # SQLite membuang zona waktu; isinya selalu UTC
    seconds = (datetime.now(timezone.utc) - moment).total_seconds()
    if seconds < 60:
        return "baru saja"
    if seconds < 3600:
        return f"{int(seconds // 60)} menit lalu"
    if seconds < 86400:
        return f"{int(seconds // 3600)} jam lalu"
    if seconds < 7 * 86400:
        return f"{int(seconds // 86400)} hari lalu"
    return moment.strftime("%d/%m/%Y")
