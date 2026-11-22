"""Halaman karya yang bisa dibuka semua orang, termasuk Guest: detail komik, baca bab, ilustrasi."""

from flask import Blueprint, abort, render_template

from app.models import Chapter, Comic, Illustration, db

bp = Blueprint("read", __name__)


@bp.route("/comics/<comic_id>")
def comic_detail(comic_id):
    # Kalau ID-nya milik ilustrasi, get_or_404(Comic, ...) juga 404 karena jenisnya beda.
    comic = db.get_or_404(Comic, comic_id)
    return render_template("read/comic.html", comic=comic)


@bp.route("/comics/<comic_id>/chapters/<int:chapter_number>")
def read_chapter(comic_id, chapter_number):
    comic = db.get_or_404(Comic, comic_id)
    chapter = Chapter.query.filter_by(comic_id=comic.id, chapter_number=chapter_number).first()
    if chapter is None:
        abort(404)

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
    )


@bp.route("/illustrations/<illustration_id>")
def illustration_detail(illustration_id):
    illustration = db.get_or_404(Illustration, illustration_id)
    return render_template("read/illustration.html", illustration=illustration)
