import os

from flask import Flask

from app.commands import create_admin
from app.models import db
from app.routes.main import bp as main_bp


def create_app():
    app = Flask(__name__)

    secret_key = os.environ.get("SECRET_KEY")
    if not secret_key:
        # Sengaja gagal di awal: tanpa SECRET_KEY, session login tidak aman.
        raise RuntimeError("SECRET_KEY belum diisi. Tambahkan SECRET_KEY=... ke file .env")

    app.config["SECRET_KEY"] = secret_key
    # Path relatif ini otomatis diletakkan di folder instance/ oleh Flask-SQLAlchemy.
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///quincy.db"
    app.config["MAX_CONTENT_LENGTH"] = 40 * 1024 * 1024  # total maks 40 MB per sekali Upload
    # Satu-satunya tempat pola email kampus (business-rules.md bagian 1).
    app.config["CAMPUS_EMAIL_PATTERN"] = r"^[0-9]{12}@mhs\.uin-antasari\.ac\.id$"

    db.init_app(app)
    app.register_blueprint(main_bp)
    app.cli.add_command(create_admin)

    with app.app_context():
        db.create_all()

    return app
