import os

from flask import Flask, render_template
from flask_wtf.csrf import CSRFError, CSRFProtect

from app.accounts import load_logged_in_user
from app.commands import create_admin
from app.models import db
from app.routes.auth import bp as auth_bp
from app.routes.main import bp as main_bp

csrf = CSRFProtect()


def create_app(test_config=None):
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
    if test_config:
        app.config.update(test_config)  # dipakai skrip tes supaya tidak menyentuh database asli

    db.init_app(app)
    # Didaftarkan sebelum CSRF, supaya navbar tetap tahu siapa yang login di halaman error CSRF.
    app.before_request(load_logged_in_user)
    csrf.init_app(app)  # semua form POST wajib membawa csrf_token

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.cli.add_command(create_admin)

    @app.errorhandler(403)
    def forbidden(error):
        return render_template("error.html", message="Kamu tidak punya akses ke halaman ini."), 403

    @app.errorhandler(CSRFError)
    def csrf_failed(error):
        message = "Formulir kedaluwarsa atau tidak valid. Muat ulang halaman lalu coba lagi."
        return render_template("error.html", message=message), 400

    with app.app_context():
        db.create_all()

    return app
