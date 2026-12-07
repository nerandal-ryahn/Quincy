"""Halaman karya yang bisa dibuka semua orang, termasuk Guest: detail komik/novel, baca bab, ilustrasi."""

from datetime import datetime, timedelta, timezone

from flask import Blueprint, abort, g, render_template, request, url_for
from sqlalchemy.exc import SQLAlchemyError

from app.models import Bookmark, Chapter, Comic, Comment, Illustration, Like, Novel, ReadingHistory, db, utc_now

bp = Blueprint("read", __name__)

COMMENTS_PER_PAGE = 20  # business-rules.md bagian 5

# Komik dan novel sama-sama punya bab. URL bab dibedakan awalannya: /comics/... atau /novels/...
# any(comics, novels): bagian pertama URL hanya boleh salah satu dari dua kata itu.
SERIAL_MODELS = {"comics": Comic, "novels": Novel}
CHAPTER_URL = "/<any(comics, novels):kind>/<work_id>/chapters/<int:chapter_number>"


@bp.route("/comics/<comic_id>")
def comic_detail(comic_id):
    # Kalau ID-nya milik ilustrasi/novel, get_or_404(Comic, ...) juga 404 karena jenisnya beda.
    comic = db.get_or_404(Comic, comic_id)
    return render_work(comic)


@bp.route("/novels/<novel_id>")
def novel_detail(novel_id):
    return render_work(db.get_or_404(Novel, novel_id))


@bp.route(CHAPTER_URL)
def read_chapter(kind, work_id, chapter_number):
    chapter = get_chapter_or_404(kind, work_id, chapter_number)
    if g.user:
        record_history(chapter)
    return render_chapter(chapter)


def record_history(chapter):
    """Simpan bab yang dibuka ke History user. Bab yang sama cukup diperbarui waktunya."""
    entry = ReadingHistory.query.filter_by(user_id=g.user.id, chapter_id=chapter.id).first()
    if entry:
        entry.read_at = utc_now()
    else:
        db.session.add(ReadingHistory(user_id=g.user.id, chapter=chapter))
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()  # History gagal disimpan tidak boleh menghalangi orang membaca


@bp.route("/illustrations/<illustration_id>")
def illustration_detail(illustration_id):
    illustration = db.get_or_404(Illustration, illustration_id)
    return render_work(illustration)


# ---------- Bantuan yang juga dipakai route Like/Comment ----------


@bp.app_template_global()
def work_url(work, **params):
    """URL halaman karya (komik, novel, atau ilustrasi). Bisa dipakai di Python dan di template."""
    if work.type == "comic":
        return url_for("read.comic_detail", comic_id=work.id, **params)
    if work.type == "novel":
        return url_for("read.novel_detail", novel_id=work.id, **params)
    return url_for("read.illustration_detail", illustration_id=work.id, **params)


@bp.app_template_global()
def url_kind(work):
    """Awalan URL bab untuk karya ini: "comics" atau "novels" (dipakai url_for route bab)."""
    return f"{work.type}s"


@bp.app_template_global()
def chapter_url(chapter, **params):
    """URL halaman baca bab, komik maupun novel. Bisa dipakai di Python dan di template."""
    return url_for(
        "read.read_chapter", kind=url_kind(chapter.work), work_id=chapter.work_id,
        chapter_number=chapter.chapter_number, **params,
    )


def get_chapter_or_404(kind, work_id, chapter_number):
    """Bab ke-n dari komik/novel. Karya tidak ada, jenisnya tidak cocok dengan URL, atau babnya tidak ada -> 404."""
    work = db.get_or_404(SERIAL_MODELS[kind], work_id)
    chapter = Chapter.query.filter_by(work_id=work.id, chapter_number=chapter_number).first()
    if chapter is None:
        abort(404)
    return chapter


def is_bookmarked(work, chapter=None):
    """Apakah user yang login sudah Bookmark karya ini (chapter=None) atau bab ini."""
    if g.user is None:
        return False
    chapter_id = chapter.id if chapter else None
    return Bookmark.query.filter_by(user_id=g.user.id, work_id=work.id, chapter_id=chapter_id).first() is not None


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
    # Komen utama saja; balasannya ikut tampil di bawah masing-masing (comment.replies).
    comments = paginate_comments(Comment.query.filter_by(work_id=work.id, chapter_id=None, parent_id=None))
    # Komik dan novel memakai halaman yang sama (sampul + daftar bab).
    template = "read/illustration.html" if work.type == "illustration" else "read/comic.html"
    return render_template(
        template,
        work=work,
        liked=liked,
        bookmarked=is_bookmarked(work),
        comments=comments,
        comment_action=url_for("interactions.add_comment", work_id=work.id),
        comment_text=comment_text,
        comment_error=comment_error,
        retry=retry,
    )


def render_chapter(chapter, comment_text="", comment_error=None, retry=False):
    """Halaman baca bab beserta Comment bab itu. Sama seperti render_work, dipakai juga saat Comment gagal."""
    work = chapter.work
    # work.chapters sudah urut nomor bab, jadi tetangganya ada di indeks sebelum/sesudah.
    index = work.chapters.index(chapter)
    previous_chapter = work.chapters[index - 1] if index > 0 else None
    next_chapter = work.chapters[index + 1] if index + 1 < len(work.chapters) else None
    return render_template(
        "read/chapter.html" if work.type == "comic" else "read/novel_chapter.html",
        work=work,
        chapter=chapter,
        bookmarked=is_bookmarked(work, chapter),
        previous_chapter=previous_chapter,
        next_chapter=next_chapter,
        comments=paginate_comments(Comment.query.filter_by(chapter_id=chapter.id, parent_id=None)),
        comment_action=url_for(
            "interactions.add_chapter_comment", kind=url_kind(work), work_id=work.id,
            chapter_number=chapter.chapter_number,
        ),
        comment_text=comment_text,
        comment_error=comment_error,
        retry=retry,
    )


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


WITA = timezone(timedelta(hours=8), "WITA")  # zona waktu Banjarmasin (kampus UIN Antasari)


@bp.app_template_filter("local_time")
def local_time(moment):
    """Contoh: "07/12/2026 21:05 WITA". Database menyimpan UTC, jadi diubah ke WITA saat ditampilkan."""
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.astimezone(WITA).strftime("%d/%m/%Y %H:%M WITA")
