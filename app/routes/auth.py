from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.security import check_password_hash, generate_password_hash

from app.accounts import is_safe_next, login_required, validate_account
from app.models import User, db

bp = Blueprint("auth", __name__)


@bp.route("/signup", methods=["GET", "POST"])
def signup():
    if g.user:
        return redirect(url_for("main.index"))
    if request.method == "GET":
        return render_template("auth/signup.html", errors={})

    username = request.form.get("username", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    errors = validate_account(username, email, password)
    if errors:
        # Password sengaja tidak dikirim balik ke form.
        return render_template("auth/signup.html", username=username, email=email, errors=errors)

    db.session.add(
        User(username=username, campus_email=email, password_hash=generate_password_hash(password))
    )
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash("Akun gagal dibuat karena ada gangguan di server. Coba lagi.", "error")
        return render_template(
            "auth/signup.html", username=username, email=email, errors={}, retry=True
        )

    flash("Akun berhasil dibuat. Silakan Login dengan email kampusmu.", "success")
    return redirect(url_for("auth.login"))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if g.user:
        return redirect(url_for("main.index"))
    if request.method == "GET":
        return render_template("auth/login.html")

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    user = User.query.filter_by(campus_email=email).first()

    # Pesan sama untuk email tidak ada dan password salah, supaya orang tidak bisa menebak email terdaftar.
    if user is None or not check_password_hash(user.password_hash, password):
        flash("Email atau password salah.", "error")
        return render_template("auth/login.html", email=email)

    session.clear()  # buang sisa session lama sebelum memulai session login baru
    session["user_id"] = user.id

    # Form Login dikirim ke URL yang sama, jadi ?next ikut terbawa di request.args.
    next_url = request.args.get("next", "")
    return redirect(next_url if is_safe_next(next_url) else url_for("main.index"))


@bp.route("/profile")
@login_required
def profile():
    # Data yang ditampilkan (username, email) sudah ada di g.user, jadi tidak perlu query lagi.
    return render_template("auth/profile.html")


@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("main.index"))
