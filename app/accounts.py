"""Aturan akun dan pengecekan akses (login + role) yang dipakai banyak route."""

import re
from functools import wraps

from flask import abort, current_app, g, redirect, request, session, url_for

from app.models import User, db

USERNAME_PATTERN = r"[A-Za-z0-9_]{3,30}"


def validate_account(username, email, password):
    """Cek isian akun baru. Kembalikan dict {nama_field: pesan error}; kosong berarti valid."""
    errors = {}
    # fullmatch, bukan match: match masih meloloskan teks yang diakhiri baris baru.
    if not re.fullmatch(USERNAME_PATTERN, username):
        errors["username"] = (
            "Username harus 3-30 karakter dan hanya berisi huruf, angka, atau garis bawah (_)."
        )
    elif User.query.filter_by(username=username).first():
        errors["username"] = "Username sudah dipakai."

    if not re.fullmatch(current_app.config["CAMPUS_EMAIL_PATTERN"], email):
        errors["email"] = "Gunakan email kampus berformat <NIM 12 digit>@mhs.uin-antasari.ac.id."
    elif User.query.filter_by(campus_email=email).first():
        errors["email"] = "Email sudah terdaftar."

    if not 8 <= len(password) <= 128:
        errors["password"] = "Password harus 8-128 karakter."
    return errors


def load_logged_in_user():
    """Dijalankan sebelum setiap request: isi g.user dengan user yang login, atau None (Guest)."""
    user_id = session.get("user_id")
    # Diambil ulang dari database tiap request, supaya perubahan role langsung terasa.
    g.user = db.session.get(User, user_id) if user_id else None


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
