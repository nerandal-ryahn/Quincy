"""Like, Comment, Delete comment, dan Report. Semua dikirim lewat form POST biasa lalu kembali ke halaman karya."""

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for
from sqlalchemy.exc import SQLAlchemyError

from app.accounts import login_required
from app.models import Comment, Like, Notification, Report, UserRole, Work, db
from app.routes.read import CHAPTER_URL, chapter_url, get_chapter_or_404, render_chapter, render_work, work_url

bp = Blueprint("interactions", __name__)

MAX_COMMENT_LENGTH = 500  # business-rules.md bagian 5
MAX_REPORT_LENGTH = 500  # business-rules.md bagian 9


def require_login(work, back_url=None):
    """Like dan Comment: semua user yang login, termasuk Admin (business-rules.md bagian 2). Guest ke Login."""
    if g.user is None:
        # abort(redirect) menghentikan route dan langsung mengirim redirect.
        # next = halaman asal (karya atau bab), bukan URL POST ini (URL POST tidak bisa dibuka lewat GET).
        abort(redirect(url_for("auth.login", next=back_url or work_url(work))))


def require_reader(work, back_url=None):
    """Report hanya untuk Reader dan Uploader. Admin tidak, karena Admin yang menangani laporan."""
    require_login(work, back_url)
    if g.user.role == UserRole.ADMIN:
        abort(403)


def read_comment_content():
    """Ambil isi Comment dari form. Hasil: (isi, pesan kesalahan atau None)."""
    # Browser mengirim baris baru sebagai \r\n; disamakan jadi \n supaya hitungan 500 karakter adil.
    content = request.form.get("content", "").replace("\r\n", "\n").strip()
    if not 1 <= len(content) <= MAX_COMMENT_LENGTH:
        return content, f"Comment wajib diisi, maksimal {MAX_COMMENT_LENGTH} karakter."
    return content, None


def notify(recipient_ids, work, like=None, comment=None):
    """Tambahkan notifikasi (disimpan bersama Like/Comment-nya dalam satu commit).

    Satu orang paling banyak satu notifikasi per aksi, dan tidak ada notifikasi untuk aksi sendiri.
    """
    for recipient_id in set(recipient_ids) - {g.user.id}:
        db.session.add(Notification(recipient_id=recipient_id, actor_id=g.user.id, work=work, like=like, comment=comment))


def notify_owner(work, like=None, comment=None):
    notify([work.owner_id], work, like=like, comment=comment)


def comment_page_url(comment, **params):
    """Halaman tempat Comment ini tampil: halaman bab atau halaman karya."""
    return chapter_url(comment.chapter, **params) if comment.chapter else work_url(comment.work, **params)


def save_comment(comment, extra_recipients=()):
    """Simpan Comment beserta notifikasinya. Hasil: True kalau berhasil.

    extra_recipients: selain pemilik karya, misalnya penulis komen yang dibalas.
    """
    try:
        db.session.add(comment)
        notify([comment.work.owner_id, *extra_recipients], comment.work, comment=comment)
        db.session.commit()
        return True
    except SQLAlchemyError:
        db.session.rollback()
        flash("Comment gagal dikirim karena ada gangguan di server. Coba lagi.")
        return False


@bp.route("/works/<work_id>/like", methods=["POST"])
def toggle_like(work_id):
    work = db.get_or_404(Work, work_id)
    require_login(work)

    existing = Like.query.filter_by(work_id=work.id, user_id=g.user.id).first()
    try:
        if existing:
            db.session.delete(existing)  # sudah Like -> Unlike; notifikasinya ikut terhapus (ON DELETE CASCADE)
        else:
            new_like = Like(work=work, user_id=g.user.id)
            db.session.add(new_like)
            notify_owner(work, like=new_like)
        db.session.commit()
    except SQLAlchemyError:
        # Termasuk tekan ganda yang ditolak batasan unik: tidak pernah ada Like dobel.
        db.session.rollback()
        flash("Like gagal disimpan karena ada gangguan di server. Coba lagi.")
    # Aksi ringan: tanpa banner Success!, cukup kembali ke tombol Like.
    return redirect(work_url(work, _anchor="like"))


@bp.route("/works/<work_id>/comments", methods=["POST"])
def add_comment(work_id):
    work = db.get_or_404(Work, work_id)
    require_login(work)

    content, error = read_comment_content()
    if error:
        return render_work(work, comment_text=content, comment_error=error), 400
    if not save_comment(Comment(work=work, user_id=g.user.id, content=content)):
        return render_work(work, comment_text=content, retry=True), 500
    return redirect(work_url(work, _anchor="comments"))


@bp.route(CHAPTER_URL + "/comments", methods=["POST"])
def add_chapter_comment(kind, work_id, chapter_number):
    chapter = get_chapter_or_404(kind, work_id, chapter_number)
    require_login(chapter.work, back_url=chapter_url(chapter))

    content, error = read_comment_content()
    if error:
        return render_chapter(chapter, comment_text=content, comment_error=error), 400
    # work_id tetap diisi komik/novelnya, supaya Delete karya ikut menghapus Comment bab.
    if not save_comment(Comment(work=chapter.work, chapter=chapter, user_id=g.user.id, content=content)):
        return render_chapter(chapter, comment_text=content, retry=True), 500
    return redirect(chapter_url(chapter, _anchor="comments"))


@bp.route("/comments/<comment_id>/reply", methods=["POST"])
def reply_comment(comment_id):
    """Balas sebuah Comment. Balasan hanya satu tingkat: membalas balasan tetap masuk ke komen utamanya."""
    target = db.get_or_404(Comment, comment_id)
    if target.is_deleted:
        abort(404)  # komen yang sudah dihapus tidak bisa dibalas
    require_login(target.work, back_url=comment_page_url(target))

    content, error = read_comment_content()
    if error:
        # Form balasan kecil, jadi cukup pesan Failed! lalu kembali ke komennya.
        flash(f"Balasan gagal dikirim. {error}")
        return redirect(comment_page_url(target, _anchor=f"comment-{target.id}"))
    reply = Comment(work=target.work, chapter=target.chapter, parent=target.parent or target,
                    user_id=g.user.id, content=content)
    # Notifikasi: pemilik karya dan penulis komen yang dibalas.
    if not save_comment(reply, extra_recipients=[target.user_id]):
        return redirect(comment_page_url(target, _anchor=f"comment-{target.id}"))
    return redirect(comment_page_url(reply, _anchor=f"comment-{reply.id}"))


@bp.route("/comments/<comment_id>/delete", methods=["POST"])
@login_required
def delete_comment(comment_id):
    comment = db.get_or_404(Comment, comment_id)
    if comment.is_deleted:
        abort(404)
    # Penulis boleh menghapus Comment miliknya, Admin boleh semua.
    if comment.user_id != g.user.id and g.user.role != UserRole.ADMIN:
        abort(403)

    # Kembali ke halaman asal Comment. Dihitung sebelum Comment dihapus.
    back_url = comment_page_url(comment, _anchor="comments")
    try:
        if comment.replies:
            # Komen utama yang punya balasan: isinya dihapus, balasannya tetap tampil (keputusan pemilik).
            comment.is_deleted = True
            comment.content = ""
            Notification.query.filter_by(comment_id=comment.id).delete()
        else:
            parent = comment.parent
            db.session.delete(comment)
            # Balasan terakhir dari komen utama yang sudah dihapus: tulisan "sudah dihapus"-nya ikut dibersihkan.
            if parent is not None and parent.is_deleted and all(reply is comment for reply in parent.replies):
                db.session.delete(parent)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash("Comment gagal dihapus karena ada gangguan di server. Coba lagi.")
    return redirect(back_url)


@bp.route("/works/<work_id>/report", methods=["GET", "POST"])
def report_work(work_id):
    return handle_report(db.get_or_404(Work, work_id))


@bp.route(CHAPTER_URL + "/report", methods=["GET", "POST"])
def report_chapter(kind, work_id, chapter_number):
    chapter = get_chapter_or_404(kind, work_id, chapter_number)
    return handle_report(chapter.work, chapter)


def handle_report(work, chapter=None):
    """Formulir dan simpan Report. chapter=None: Report untuk karya; terisi: Report untuk bab itu."""
    back_url = chapter_url(chapter) if chapter else work_url(work)  # tujuan Cancel dan setelah terkirim
    require_reader(work, back_url=back_url)
    page = {"work": work, "chapter": chapter, "back_url": back_url}
    if request.method == "GET":
        return render_template("report.html", reason="", **page)

    reason = request.form.get("reason", "").replace("\r\n", "\n").strip()
    if not 1 <= len(reason) <= MAX_REPORT_LENGTH:
        error = f"Alasan wajib diisi, maksimal {MAX_REPORT_LENGTH} karakter."
        return render_template("report.html", reason=reason, error=error, **page), 400

    try:
        # work_id tetap diisi komik/novelnya, supaya Delete karya ikut menghapus laporan bab. Status default OPEN.
        db.session.add(Report(work=work, chapter=chapter, reporter=g.user, reason=reason))
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash("Laporan gagal dikirim karena ada gangguan di server. Coba lagi.")
        return render_template("report.html", reason=reason, retry=True, **page), 500

    flash("Laporan terkirim dan diteruskan ke Admin. Terima kasih sudah membantu menjaga Quincy.", "success")
    return redirect(back_url)
