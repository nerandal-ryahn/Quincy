"""Aturan akun dan pengecekan akses (login + role) yang dipakai banyak route."""

import re
from datetime import timedelta, timezone
from functools import wraps

from flask import abort, current_app, g, redirect, request, session, url_for
from sqlalchemy.exc import SQLAlchemyError

from app.models import User, db, utc_now

# Username: huruf A-Z/a-z, angka, dan spasi, 3-300 karakter (business-rules.md bagian 1).
USERNAME_PATTERN = r"[A-Za-z0-9 ]{3,300}"
USERNAME_RULE = "Username harus 3-300 karakter dan hanya berisi huruf (A-Z), angka, atau spasi."


def normalize_username(raw):
    """Buang spasi di awal/akhir dan jadikan spasi ganda satu spasi: "  Budi   S " -> "Budi S"."""
    # Hanya spasi biasa yang dirapikan; tab atau baris baru tetap ada supaya ditolak oleh pengecekan format.
    return " ".join(part for part in (raw or "").split(" ") if part)


def is_valid_username_format(username):
    # fullmatch, bukan match: match masih meloloskan teks yang diakhiri baris baru.
    return re.fullmatch(USERNAME_PATTERN, username) is not None


def validate_username(username, current_user=None):
    """Pesan error untuk username (sudah dinormalisasi), atau None kalau sah.

    current_user: diisi saat ganti username, supaya username miliknya sendiri tidak dianggap "sudah dipakai"
    (misalnya hanya mengganti huruf kecil jadi besar: "budi" -> "Budi").
    """
    if not is_valid_username_format(username):
        return USERNAME_RULE
    taken = User.query.filter_by(username=username).first()  # NOCASE: Budi = budi
    if taken and taken is not current_user:
        return "Username sudah dipakai."
    return None


def validate_account(username, email, password):
    """Cek isian akun baru. Kembalikan dict {nama_field: pesan error}; kosong berarti valid."""
    errors = {}
    username_error = validate_username(username)
    if username_error:
        errors["username"] = username_error

    if not re.fullmatch(current_app.config["CAMPUS_EMAIL_PATTERN"], email):
        errors["email"] = "Gunakan email kampus berformat <NIM 12 digit>@mhs.uin-antasari.ac.id."
    elif User.query.filter_by(campus_email=email).first():
        errors["email"] = "Email sudah terdaftar."

    if not 8 <= len(password) <= 128:
        errors["password"] = "Password harus 8-128 karakter."
    return errors


ACTIVE_UPDATE_INTERVAL = timedelta(minutes=5)


def load_logged_in_user():
    """Dijalankan sebelum setiap request: isi g.user dengan user yang login, atau None (Guest)."""
    user_id = session.get("user_id")
    # Diambil ulang dari database tiap request, supaya perubahan role langsung terasa.
    g.user = db.session.get(User, user_id) if user_id else None
    if g.user is not None:
        mark_active(g.user)


def mark_active(user):
    """Catat waktu terakhir aktif. Paling sering 5 menit sekali, supaya database tidak ditulis di setiap klik."""
    now = utc_now()
    last = user.last_active_at
    if last is not None and last.tzinfo is None:
        last = last.replace(tzinfo=timezone.utc)  # SQLite membuang zona waktu; isinya selalu UTC
    if last is None or now - last >= ACTIVE_UPDATE_INTERVAL:
        user.last_active_at = now
        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()  # gagal mencatat waktu aktif tidak boleh membuat halaman gagal dibuka


def is_safe_next(target):
    # Hanya terima path di web ini sendiri ("/upload"), bukan "//situs-lain.com" atau "/\situs-lain.com".
    # isprintable: tolak tab/baris baru. Browser membuang tab, jadi "/<tab>/situs-lain.com" jadi "//situs-lain.com",
    # dan baris baru di header Location membuat server error.
    return (
        target.startswith("/")
        and not target.startswith("//")
        and "\\" not in target
        and target.isprintable()
    )


def redirect_to_login():
    next_url = request.full_path.rstrip("?")  # full_path selalu diakhiri "?" kalau tanpa query
    return redirect(url_for("auth.login", next=next_url))


def login_required(view):
    """Halaman khusus user yang login. Guest diarahkan ke Login lalu kembali ke sini."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            return redirect_to_login()
        return view(*args, **kwargs)

    return wrapped


def role_required(*roles):
    """Halaman khusus role tertentu, contoh: @role_required(UserRole.ADMIN)."""

    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if g.user is None:
                return redirect_to_login()
            if g.user.role not in roles:
                abort(403)
            return view(*args, **kwargs)

        return wrapped

    return decorator
