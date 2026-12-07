from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.security import check_password_hash, generate_password_hash

from app.accounts import is_safe_next, login_required, normalize_username, validate_account, validate_username
from app.models import Comic, Illustration, Novel, User, db
from app.uploads import MAX_AVATAR_SIZE, delete_files, has_file, save_avatar, validate_image

bp = Blueprint("auth", __name__)


@bp.route("/signup", methods=["GET", "POST"])
def signup():
    if g.user:
        return redirect(url_for("main.index"))
    if request.method == "GET":
        return render_template("auth/signup.html", errors={})

    username = normalize_username(request.form.get("username", ""))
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


@bp.route("/profile/username", methods=["POST"])
@login_required
def change_username():
    username = normalize_username(request.form.get("username", ""))
    error = validate_username(username, current_user=g.user)
    if error:
        # Halaman dirender ulang (bukan redirect) supaya username yang sudah diketik tidak hilang.
        return render_template("auth/profile.html", new_username=username, username_error=error), 400

    g.user.username = username
    try:
        db.session.commit()
    except SQLAlchemyError:
        # Termasuk dua orang mengambil username yang sama di detik yang sama (ditolak aturan unik).
        db.session.rollback()
        return render_template(
            "auth/profile.html", new_username=username, retry_username=True,
            username_error="Username gagal disimpan karena ada gangguan di server. Coba lagi.",
        ), 500
    flash("Username berhasil diganti.", "success")
    return redirect(url_for("auth.profile"))


@bp.route("/profile/avatar", methods=["POST"])
@login_required
def change_avatar():
    # Browser mengirim hasil crop lewat form biasa, jadi hasilnya cukup pesan flash + kembali ke Profile.
    avatar = request.files.get("avatar")
    if has_file(avatar):
        error = validate_image(avatar, MAX_AVATAR_SIZE, "Foto profil")
    else:
        error = "Foto profil: pilih gambar dulu."
    if error:
        flash(error, "error")
        return redirect(url_for("auth.profile"))

    old_url = g.user.avatar_url
    new_url = None
    try:
        new_url = save_avatar(avatar)
        g.user.avatar_url = new_url
        db.session.commit()
    except (OSError, SQLAlchemyError):
        db.session.rollback()
        if new_url:
            delete_files([new_url])
        flash("Foto profil gagal disimpan karena ada gangguan di server. Coba lagi.", "error")
        return redirect(url_for("auth.profile"))

    # Foto lama baru dihapus setelah foto baru pasti tersimpan.
    if old_url:
        delete_files([old_url])
    flash("Foto profil berhasil diganti.", "success")
    return redirect(url_for("auth.profile"))


@bp.route("/users/<username>")
def user_profile(username):
    """Profile publik: foto, username, dan karya pengguna itu. Email tidak ditampilkan (berisi NIM)."""
    user = User.query.filter_by(username=username).first_or_404()
    if g.user and g.user.id == user.id:
        return redirect(url_for("auth.profile"))  # Profile sendiri punya tombol ganti foto dan Log Out
    # shortcut: semua karya tampil tanpa halaman, tambah pagination kalau ada pengguna dengan puluhan karya.
    comics = Comic.query.filter_by(owner_id=user.id).order_by(Comic.published_at.desc()).all()
    novels = Novel.query.filter_by(owner_id=user.id).order_by(Novel.published_at.desc()).all()
    illustrations = (
        Illustration.query.filter_by(owner_id=user.id).order_by(Illustration.published_at.desc()).all()
    )
    return render_template(
        "auth/user_profile.html", user=user, comics=comics, novels=novels, illustrations=illustrations
    )


@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("main.index"))
