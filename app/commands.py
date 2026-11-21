import click
from werkzeug.security import generate_password_hash

from app.accounts import validate_account
from app.models import User, UserRole, db


@click.command("create-admin")
@click.option("--username", prompt="Username")
@click.option("--email", prompt="Email kampus")
@click.password_option(prompt="Password", confirmation_prompt="Ulangi password")
def create_admin(username, email, password):
    """Buat akun Admin (Admin tidak bisa dibuat lewat Sign Up)."""
    username = username.strip()
    email = email.strip().lower()

    # Aturannya sama persis dengan Sign Up.
    errors = validate_account(username, email, password)
    if errors:
        raise click.ClickException(" ".join(errors.values()))

    admin = User(
        username=username,
        campus_email=email,
        password_hash=generate_password_hash(password),
        role=UserRole.ADMIN,
    )
    db.session.add(admin)
    db.session.commit()
    click.echo(f"Akun Admin '{username}' berhasil dibuat.")
