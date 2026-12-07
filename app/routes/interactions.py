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


def notify_owner(work, like=None, comment=None):
    """Tambahkan notifikasi untuk pemilik karya (disimpan bersama Like/Comment-nya dalam satu commit).

    Like/Comment pemilik di karyanya sendiri tidak memunculkan notifikasi.
    """
    if work.owner_id != g.user.id:
        db.session.add(Notification(recipient_id=work.owner_id, actor_id=g.user.id, work=work, like=like, comment=comment))


def save_comment(comment):
    """Simpan Comment beserta notifikasinya. Hasil: True kalau berhasil."""
    try:
        db.session.add(comment)
        notify_owner(comment.work, comment=comment)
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


@bp.route("/comments/<comment_id>/delete", methods=["POST"])
@login_required
def delete_comment(comment_id):
    comment = db.get_or_404(Comment, comment_id)
    # Penulis boleh menghapus Comment miliknya, Admin boleh semua.
    if comment.user_id != g.user.id and g.user.role != UserRole.ADMIN:
        abort(403)

    # Kembali ke halaman asal Comment: halaman bab atau halaman karya. Dihitung sebelum Comment dihapus.
    if comment.chapter:
        back_url = chapter_url(comment.chapter, _anchor="comments")
    else:
        back_url = work_url(comment.work, _anchor="comments")
    try:
        db.session.delete(comment)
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
