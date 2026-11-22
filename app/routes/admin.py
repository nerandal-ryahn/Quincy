"""Halaman khusus Admin: daftar laporan dan tandai laporan selesai.

Delete karya dari laporan memakai route yang sama dengan pemilik (/works/<id>/delete di edit.py).
"""

from flask import Blueprint, flash, redirect, render_template, url_for
from sqlalchemy.exc import SQLAlchemyError

from app.accounts import role_required
from app.models import Report, ReportStatus, UserRole, db

bp = Blueprint("admin", __name__, url_prefix="/admin")

admin_only = role_required(UserRole.ADMIN)


@bp.route("/reports")
@admin_only
def reports():
    # shortcut: semua laporan OPEN tampil tanpa paginasi; tambahkan paginasi kalau laporan mulai ratusan.
    open_reports = (
        Report.query.filter_by(status=ReportStatus.OPEN).order_by(Report.created_at.desc()).all()
    )
    return render_template("admin/reports.html", reports=open_reports)


@bp.route("/reports/<report_id>/resolve", methods=["POST"])
@admin_only
def resolve_report(report_id):
    report = db.get_or_404(Report, report_id)
    try:
        report.status = ReportStatus.RESOLVED
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash("Laporan gagal ditandai selesai karena ada gangguan di server. Coba lagi.")
        return redirect(url_for("admin.reports"))

    flash(f'Laporan untuk "{report.work.title}" ditandai selesai.', "success")
    return redirect(url_for("admin.reports"))
