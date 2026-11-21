import re

import click
from flask import current_app
from werkzeug.security import generate_password_hash

from app.models import User, UserRole, db

USERNAME_PATTERN = r"^[A-Za-z0-9_]{3,30}$"


@click.command("create-admin")
@click.option("--username", prompt="Username")
@click.option("--email", prompt="Email kampus")
@click.password_option(prompt="Password", confirmation_prompt="Ulangi password")
def create_admin(username, email, password):
    """Buat akun Admin (Admin tidak bisa dibuat lewat Sign Up)."""
    email = email.strip().lower()

    if not re.match(USERNAME_PATTERN, username):
        raise click.ClickException("Username harus 3-30 karakter: huruf, angka, atau garis bawah.")
    if not re.match(current_app.config["CAMPUS_EMAIL_PATTERN"], email):
        raise click.ClickException("Email harus berformat <NIM 12 digit>@mhs.uin-antasari.ac.id.")
    if not 8 <= len(password) <= 128:
        raise click.ClickException("Password harus 8-128 karakter.")
    # Kolom username memakai NOCASE, jadi pencarian ini tidak membedakan huruf besar/kecil.
    if User.query.filter_by(username=username).first():
        raise click.ClickException("Username sudah dipakai.")
    if User.query.filter_by(campus_email=email).first():
        raise click.ClickException("Email sudah terdaftar.")

    admin = User(
        username=username,
        campus_email=email,
        password_hash=generate_password_hash(password),
        role=UserRole.ADMIN,
    )
    db.session.add(admin)
    db.session.commit()
    click.echo(f"Akun Admin '{username}' berhasil dibuat.")
