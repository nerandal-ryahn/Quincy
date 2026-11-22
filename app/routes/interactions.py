"""Like, Comment, Delete comment, dan Report. Semua dikirim lewat form POST biasa lalu kembali ke halaman karya."""

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for
from sqlalchemy.exc import SQLAlchemyError

from app.accounts import login_required
from app.models import Comment, Like, Report, UserRole, Work, db
from app.routes.read import render_work, work_url

bp = Blueprint("interactions", __name__)

MAX_COMMENT_LENGTH = 500  # business-rules.md bagian 5
MAX_REPORT_LENGTH = 500  # business-rules.md bagian 9


def require_reader(work):
    """Like, Comment, dan Report hanya untuk Reader dan Uploader (Admin tidak, business-rules.md bagian 2)."""
    if g.user is None:
        # abort(redirect) menghentikan route dan langsung mengirim redirect.
        # next = halaman karya, bukan URL POST ini (URL POST tidak bisa dibuka lewat GET).
        abort(redirect(url_for("auth.login", next=work_url(work))))
    if g.user.role == UserRole.ADMIN:
        abort(403)


@bp.route("/works/<work_id>/like", methods=["POST"])
def toggle_like(work_id):
    work = db.get_or_404(Work, work_id)
    require_reader(work)

    existing = Like.query.filter_by(work_id=work.id, user_id=g.user.id).first()
    try:
        if existing:
            db.session.delete(existing)  # sudah Like -> Unlike
        else:
            db.session.add(Like(work=work, user_id=g.user.id))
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
    require_reader(work)

    # Browser mengirim baris baru sebagai \r\n; disamakan jadi \n supaya hitungan 500 karakter adil.
    content = request.form.get("content", "").replace("\r\n", "\n").strip()
    if not 1 <= len(content) <= MAX_COMMENT_LENGTH:
        error = f"Comment wajib diisi, maksimal {MAX_COMMENT_LENGTH} karakter."
        return render_work(work, comment_text=content, comment_error=error), 400

    try:
        db.session.add(Comment(work=work, user_id=g.user.id, content=content))
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash("Comment gagal dikirim karena ada gangguan di server. Coba lagi.")
        return render_work(work, comment_text=content, retry=True), 500
    return redirect(work_url(work, _anchor="comments"))


@bp.route("/comments/<comment_id>/delete", methods=["POST"])
@login_required
def delete_comment(comment_id):
    comment = db.get_or_404(Comment, comment_id)
    # Penulis boleh menghapus Comment miliknya, Admin boleh semua.
    if comment.user_id != g.user.id and g.user.role != UserRole.ADMIN:
        abort(403)

    work = comment.work
    try:
        db.session.delete(comment)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash("Comment gagal dihapus karena ada gangguan di server. Coba lagi.")
    return redirect(work_url(work, _anchor="comments"))


@bp.route("/works/<work_id>/report", methods=["GET", "POST"])
def report_work(work_id):
    work = db.get_or_404(Work, work_id)
    require_reader(work)
    if request.method == "GET":
        return render_template("report.html", work=work, reason="")

    reason = request.form.get("reason", "").replace("\r\n", "\n").strip()
    if not 1 <= len(reason) <= MAX_REPORT_LENGTH:
        error = f"Alasan wajib diisi, maksimal {MAX_REPORT_LENGTH} karakter."
        return render_template("report.html", work=work, reason=reason, error=error), 400

    try:
        db.session.add(Report(work=work, reporter=g.user, reason=reason))  # status default OPEN
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash("Laporan gagal dikirim karena ada gangguan di server. Coba lagi.")
        return render_template("report.html", work=work, reason=reason, retry=True), 500

    flash("Laporan terkirim dan diteruskan ke Admin. Terima kasih sudah membantu menjaga Quincy.", "success")
    return redirect(work_url(work))
