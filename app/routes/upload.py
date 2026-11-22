from flask import Blueprint, flash, g, jsonify, render_template, request, url_for
from sqlalchemy.exc import SQLAlchemyError

from app.accounts import role_required
from app.models import Chapter, Comic, ComicImage, UserRole, db
from app.uploads import (
    MAX_CHAPTER_IMAGE_SIZE,
    MAX_COVER_SIZE,
    MAX_IMAGES_PER_CHAPTER,
    MAX_TOTAL_UPLOAD_SIZE,
    delete_files,
    has_file,
    save_image,
    validate_image,
)

bp = Blueprint("upload", __name__, url_prefix="/upload")

# Admin tidak Upload (business-rules.md bagian 2).
can_upload = role_required(UserRole.READER, UserRole.UPLOADER)


@bp.route("")
@can_upload
def index():
    return render_template("upload/index.html")


@bp.route("/comic", methods=["GET", "POST"])
@can_upload
def comic():
    if request.method == "GET":
        return render_template("upload/comic.html", max_total=MAX_TOTAL_UPLOAD_SIZE)

    # Form ini dikirim lewat JavaScript (static/js/upload.js), jadi balasannya JSON, bukan halaman.
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    chapter_title = request.form.get("chapter_title", "").strip()
    cover = request.files.get("cover")
    # Urutan file di sini = urutan yang diatur uploader di halaman.
    images = [f for f in request.files.getlist("images") if has_file(f)]

    errors = validate_comic_form(title, description, chapter_title, cover, images)
    if errors:
        return jsonify(errors=errors), 400

    new_comic = save_new_comic(title, description, chapter_title, cover, images)
    if new_comic is None:
        message = "Karya gagal diunggah karena ada gangguan saat menyimpan. Coba lagi."
        return jsonify(message=message), 500

    flash(f'Komik "{new_comic.title}" berhasil diunggah.', "success")
    # TODO Blok 5: arahkan ke halaman detail komik.
    return jsonify(redirect=url_for("main.index"))


def validate_comic_form(title, description, chapter_title, cover, images):
    """Kembalikan dict {nama_field: pesan error}; kosong berarti valid."""
    errors = {}
    if not 1 <= len(title) <= 100:
        errors["title"] = "Judul wajib diisi, maksimal 100 karakter."
    if len(description) > 1000:
        errors["description"] = "Deskripsi maksimal 1000 karakter."
    if not 1 <= len(chapter_title) <= 100:
        errors["chapter_title"] = "Judul bab wajib diisi, maksimal 100 karakter."

    if not has_file(cover):
        errors["cover"] = "Sampul wajib dipilih."
    else:
        error = validate_image(cover, MAX_COVER_SIZE, "Sampul")
        if error:
            errors["cover"] = error

    if not 1 <= len(images) <= MAX_IMAGES_PER_CHAPTER:
        errors["images"] = f"Pilih 1-{MAX_IMAGES_PER_CHAPTER} gambar bab."
    else:
        for number, image in enumerate(images, start=1):
            error = validate_image(image, MAX_CHAPTER_IMAGE_SIZE, f"Gambar ke-{number} ({image.filename})")
            if error:
                errors["images"] = error
                break
    return errors


def save_new_comic(title, description, chapter_title, cover, images):
    """Simpan file lalu data komik sekaligus. Kalau ada yang gagal, semuanya dibatalkan (return None)."""
    saved_files = []
    try:
        cover_url = save_image(cover, "covers")
        saved_files.append(cover_url)

        new_comic = Comic(owner=g.user, title=title, description=description, cover_url=cover_url)
        chapter = Chapter(comic=new_comic, chapter_number=1, title=chapter_title)
        for position, image in enumerate(images, start=1):
            file_url = save_image(image, "chapters")
            saved_files.append(file_url)
            chapter.images.append(ComicImage(file_url=file_url, position=position))

        # Upload pertama yang berhasil menjadikan Reader sebagai Uploader, dalam commit yang sama.
        if g.user.role == UserRole.READER:
            g.user.role = UserRole.UPLOADER

        db.session.add(new_comic)
        db.session.commit()
        return new_comic
    except (OSError, SQLAlchemyError):
        # Tidak boleh ada data setengah jadi: batalkan database dan hapus file yang sudah tersimpan.
        db.session.rollback()
        delete_files(saved_files)
        return None
