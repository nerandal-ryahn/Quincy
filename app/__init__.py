import os

from flask import Flask, render_template
from flask_wtf.csrf import CSRFError, CSRFProtect
from sqlalchemy import inspect, text

from app.accounts import load_logged_in_user
from app.commands import create_admin, seed_demo
from app.models import db
from app.routes.admin import bp as admin_bp
from app.routes.auth import bp as auth_bp
from app.routes.edit import bp as edit_bp
from app.routes.interactions import bp as interactions_bp
from app.routes.main import bp as main_bp
from app.routes.read import bp as read_bp
from app.routes.upload import bp as upload_bp
from app.uploads import MAX_TOTAL_UPLOAD_SIZE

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
    app.config["MAX_CONTENT_LENGTH"] = MAX_TOTAL_UPLOAD_SIZE  # Flask menolak request yang lebih besar
    # Di hosting HTTPS isi SESSION_COOKIE_SECURE=1 di .env: cookie login hanya dikirim lewat HTTPS.
    # Di laptop (http://127.0.0.1) biarkan kosong, kalau tidak Login tidak akan pernah tersimpan.
    app.config["SESSION_COOKIE_SECURE"] = os.environ.get("SESSION_COOKIE_SECURE") == "1"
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
    app.register_blueprint(read_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(interactions_bp)
    app.register_blueprint(edit_bp)
    app.register_blueprint(admin_bp)
    app.cli.add_command(create_admin)
    app.cli.add_command(seed_demo)

    @app.errorhandler(403)
    def forbidden(error):
        return render_template("error.html", message="Kamu tidak punya akses ke halaman ini."), 403

    @app.errorhandler(404)
    def not_found(error):
        # Dipakai juga untuk Comment yang sudah tidak ada, jadi kalimatnya umum.
        message = "Halaman yang kamu cari tidak ditemukan. Mungkin sudah dihapus."
        return render_template("error.html", message=message), 404

    @app.errorhandler(CSRFError)
    def csrf_failed(error):
        message = "Formulir kedaluwarsa atau tidak valid. Muat ulang halaman lalu coba lagi."
        return render_template("error.html", message=message), 400

    @app.errorhandler(413)
    def too_large(error):
        # Hanya form Upload yang mengirim file besar, dan form itu membaca balasan JSON.
        return {"message": "Total ukuran file melebihi 40 MB. Kurangi jumlah atau ukuran gambar."}, 413

    with app.app_context():
        db.create_all()
        add_missing_columns()

    return app


# Kolom yang ditambahkan setelah MVP: (tabel, kolom, perintah SQL yang dijalankan kalau kolomnya belum ada).
NEW_COLUMNS = [
    ("comments", "chapter_id", [  # Comment per bab (database.md, tabel comments)
        "ALTER TABLE comments ADD COLUMN chapter_id VARCHAR(36) REFERENCES chapters (id) ON DELETE CASCADE",
        "CREATE INDEX IF NOT EXISTS ix_comments_chapter_created ON comments (chapter_id, created_at)",
    ]),
    ("reports", "chapter_id", [  # Report per bab (database.md, tabel reports)
        "ALTER TABLE reports ADD COLUMN chapter_id VARCHAR(36) REFERENCES chapters (id) ON DELETE CASCADE",
    ]),
    ("users", "avatar_url", [  # Foto profil (database.md, tabel users)
        "ALTER TABLE users ADD COLUMN avatar_url VARCHAR(255)",
    ]),
]


def add_missing_columns():
    """create_all() tidak menambah kolom ke tabel yang sudah ada, jadi kolom baru ditambahkan di sini sekali saja.

    Teks SQL-nya tetap (bukan dari input user), jadi aman.
    """
    for table, column, statements in NEW_COLUMNS:
        existing = [c["name"] for c in inspect(db.engine).get_columns(table)]
        if column not in existing:
            with db.engine.begin() as connection:
                for statement in statements:
                    connection.execute(text(statement))
