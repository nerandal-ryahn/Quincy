"""Halaman pribadi user: Setting (menu History, Bookmark, Log Out), History baca, Bookmark, dan Notifikasi."""

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for
from sqlalchemy.exc import SQLAlchemyError

from app.accounts import login_required
from app.models import Bookmark, Notification, ReadingHistory, Work, db
from app.routes.read import CHAPTER_URL, chapter_url, get_chapter_or_404, work_url

bp = Blueprint("me", __name__)

PER_PAGE = 20
PANEL_SIZE = 10  # jumlah notifikasi di panel lonceng; sisanya di halaman "Lihat semua"


@bp.app_context_processor
def inject_unread_notifications():
    """Jumlah notifikasi belum dibaca, untuk angka merah di lonceng navbar (semua halaman)."""
    user = getattr(g, "user", None)
    if user is None:
        return {"unread_notifications": 0}
    return {"unread_notifications": Notification.query.filter_by(recipient_id=user.id, is_read=False).count()}


@bp.route("/settings")
def settings():
    # Bisa dibuka Guest; tombol History dan Bookmark di dalamnya baru minta Login saat diklik.
    return render_template("me/settings.html")


@bp.route("/history")
@login_required
def history():
    entries = (
        ReadingHistory.query.filter_by(user_id=g.user.id)
        .order_by(ReadingHistory.read_at.desc())
        .paginate(page=request.args.get("page", 1, type=int), per_page=PER_PAGE, error_out=False)
    )
    return render_template("me/history.html", entries=entries)


@bp.route("/bookmarks")
@login_required
def bookmarks():
    items = (
        Bookmark.query.filter_by(user_id=g.user.id)
        .order_by(Bookmark.created_at.desc())
        .paginate(page=request.args.get("page", 1, type=int), per_page=PER_PAGE, error_out=False)
    )
    return render_template("me/bookmarks.html", items=items)


@bp.route("/works/<work_id>/bookmark", methods=["POST"])
def toggle_work_bookmark(work_id):
    work = db.get_or_404(Work, work_id)
    return toggle_bookmark(work, None, back_url=work_url(work))


@bp.route(CHAPTER_URL + "/bookmark", methods=["POST"])
def toggle_chapter_bookmark(kind, work_id, chapter_number):
    chapter = get_chapter_or_404(kind, work_id, chapter_number)
    return toggle_bookmark(chapter.work, chapter, back_url=chapter_url(chapter))


def toggle_bookmark(work, chapter, back_url):
    """Bookmark atau batalkan Bookmark (tekan sekali simpan, tekan lagi batal). Guest diarahkan ke Login."""
    if g.user is None:
        return redirect(url_for("auth.login", next=back_url))
    existing = Bookmark.query.filter_by(
        user_id=g.user.id, work_id=work.id, chapter_id=chapter.id if chapter else None
    ).first()
    try:
        if existing:
            db.session.delete(existing)
        else:
            db.session.add(Bookmark(user_id=g.user.id, work=work, chapter=chapter))
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash("Bookmark gagal disimpan karena ada gangguan di server. Coba lagi.")
    # Aksi ringan seperti Like: tanpa banner Success!, cukup tombolnya berubah.
    return redirect(back_url + ("" if chapter else "#like"))


@bp.route("/bookmarks/<bookmark_id>/delete", methods=["POST"])
@login_required
def delete_bookmark(bookmark_id):
    bookmark = db.get_or_404(Bookmark, bookmark_id)
    if bookmark.user_id != g.user.id:
        abort(404)  # Bookmark orang lain dianggap tidak ada
    try:
        db.session.delete(bookmark)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash("Bookmark gagal dihapus karena ada gangguan di server. Coba lagi.")
    return redirect(url_for("me.bookmarks"))


@bp.route("/notifications")
@login_required
def notifications():
    """Daftar notifikasi. ?panel=1: versi pendek untuk panel lonceng (dimuat static/js/main.js).

    Membuka daftar ini membuat semua notifikasi dianggap sudah dibaca (keputusan pemilik), jadi angka merah hilang.
    """
    query = Notification.query.filter_by(recipient_id=g.user.id).order_by(Notification.created_at.desc())
    if request.args.get("panel") == "1":
        html = render_template("me/_notification_panel.html", items=query.limit(PANEL_SIZE).all())
    else:
        page = query.paginate(page=request.args.get("page", 1, type=int), per_page=PER_PAGE, error_out=False)
        html = render_template("me/notifications.html", page=page)
    # Halaman dirender dulu (supaya notifikasi baru masih ditandai "baru"), baru setelah itu ditandai dibaca.
    try:
        Notification.query.filter_by(recipient_id=g.user.id, is_read=False).update({"is_read": True})
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()  # gagal menandai dibaca: notifikasinya tetap tampil, hanya angkanya belum hilang
    return html
