from flask import Blueprint, abort, flash, g, jsonify, render_template, request, url_for
from sqlalchemy.exc import SQLAlchemyError

from app.accounts import role_required
from app.models import Chapter, Comic, ComicImage, Illustration, IllustrationImage, UserRole, db
from app.uploads import (
    MAX_CHAPTER_IMAGE_SIZE,
    MAX_COVER_SIZE,
    MAX_ILLUSTRATION_SIZE,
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

# Semua form Upload dikirim lewat JavaScript (static/js/upload.js), jadi balasan POST berupa JSON.
SAVE_FAILED_MESSAGE = "Karya gagal diunggah karena ada gangguan saat menyimpan. Coba lagi."


@bp.route("")
@can_upload
def index():
    return render_template("upload/index.html")


@bp.route("/comic", methods=["GET", "POST"])
@can_upload
def comic():
    if request.method == "GET":
        return render_template("upload/comic.html", max_total=MAX_TOTAL_UPLOAD_SIZE)

    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    chapter_title = request.form.get("chapter_title", "").strip()
    cover = request.files.get("cover")
    images = get_files("images")  # urutan file = urutan yang diatur uploader

    errors = validate_work_info(title, description)
    errors.update(validate_chapter(chapter_title, images))
    if not has_file(cover):
        errors["cover"] = "Sampul wajib dipilih."
    else:
        error = validate_image(cover, MAX_COVER_SIZE, "Sampul")
        if error:
            errors["cover"] = error
    if errors:
        return jsonify(errors=errors), 400

    new_comic = save_new_comic(title, description, chapter_title, cover, images)
    if new_comic is None:
        return jsonify(message=SAVE_FAILED_MESSAGE), 500

    flash(f'Komik "{new_comic.title}" berhasil diunggah.', "success")
    return jsonify(redirect=url_for("read.comic_detail", comic_id=new_comic.id))


@bp.route("/illustration", methods=["GET", "POST"])
@can_upload
def illustration():
    if request.method == "GET":
        return render_template("upload/illustration.html", max_total=MAX_TOTAL_UPLOAD_SIZE)

    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    images = get_files("image")

    errors = validate_work_info(title, description)
    if len(images) != 1:
        errors["image"] = "Pilih tepat 1 gambar ilustrasi."
    else:
        error = validate_image(images[0], MAX_ILLUSTRATION_SIZE, "Gambar ilustrasi")
        if error:
            errors["image"] = error
    if errors:
        return jsonify(errors=errors), 400

    new_illustration = save_new_illustration(title, description, images[0])
    if new_illustration is None:
        return jsonify(message=SAVE_FAILED_MESSAGE), 500

    flash(f'Ilustrasi "{new_illustration.title}" berhasil diunggah.', "success")
    return jsonify(redirect=url_for("read.illustration_detail", illustration_id=new_illustration.id))


@bp.route("/chapter", methods=["GET", "POST"])
@role_required(UserRole.UPLOADER)  # bab lanjutan butuh komik, jadi hanya untuk Uploader
def chapter():
    if request.method == "GET":
        selected_id = request.args.get("comic", "")
        if selected_id:
            get_own_comic(selected_id)  # 404/403 kalau komik tidak ada atau bukan milik sendiri
        my_comics = Comic.query.filter_by(owner_id=g.user.id).order_by(Comic.title).all()
        return render_template(
            "upload/chapter.html",
            comics=my_comics,
            selected_id=selected_id,
            max_total=MAX_TOTAL_UPLOAD_SIZE,
        )

    comic_id = request.form.get("comic_id", "")
    chapter_title = request.form.get("chapter_title", "").strip()
    images = get_files("images")

    # Hak akses dicek sebelum isian (sama seperti Edit): komik orang lain langsung 403.
    target_comic = get_own_comic(comic_id) if comic_id else None
    errors = validate_chapter(chapter_title, images)
    if target_comic is None:
        errors["comic_id"] = "Pilih komik terlebih dahulu."
    if errors:
        return jsonify(errors=errors), 400

    new_chapter = save_next_chapter(target_comic, chapter_title, images)
    if new_chapter is None:
        return jsonify(message=SAVE_FAILED_MESSAGE), 500

    flash(f'Bab {new_chapter.chapter_number} "{new_chapter.title}" berhasil diunggah.', "success")
    return jsonify(redirect=url_for("read.comic_detail", comic_id=target_comic.id))


# ---------- Bantuan: ambil data dan validasi ----------


def get_files(field_name):
    return [f for f in request.files.getlist(field_name) if has_file(f)]


def get_own_comic(comic_id):
    """Ambil komik milik user yang login. Komik tidak ada -> 404, milik orang lain -> 403."""
    found = db.session.get(Comic, comic_id)
    if found is None:
        abort(404)
    if found.owner_id != g.user.id:
        abort(403)
    return found


def validate_work_info(title, description):
    errors = {}
    if not 1 <= len(title) <= 100:
        errors["title"] = "Judul wajib diisi, maksimal 100 karakter."
    if len(description) > 1000:
        errors["description"] = "Deskripsi maksimal 1000 karakter."
    return errors


def validate_chapter(chapter_title, images):
    errors = {}
    if not 1 <= len(chapter_title) <= 100:
        errors["chapter_title"] = "Judul bab wajib diisi, maksimal 100 karakter."
    if not 1 <= len(images) <= MAX_IMAGES_PER_CHAPTER:
        errors["images"] = f"Pilih 1-{MAX_IMAGES_PER_CHAPTER} gambar bab."
    else:
        for number, image in enumerate(images, start=1):
            error = validate_image(image, MAX_CHAPTER_IMAGE_SIZE, f"Gambar ke-{number} ({image.filename})")
            if error:
                errors["images"] = error
                break
    return errors


# ---------- Bantuan: simpan ----------
# Pola semua fungsi simpan: simpan file dulu, lalu commit database sekali jalan.
# Kalau ada yang gagal, cancel_upload membatalkan database dan menghapus file yang sudah tersimpan,
# supaya tidak ada data setengah jadi.


def save_new_comic(title, description, chapter_title, cover, images):
    saved_files = []
    try:
        cover_url = save_image(cover, "covers")
        saved_files.append(cover_url)
        new_comic = Comic(owner=g.user, title=title, description=description, cover_url=cover_url)
        new_chapter = Chapter(comic=new_comic, chapter_number=1, title=chapter_title)
        add_chapter_images(new_chapter, images, saved_files)
        db.session.add(new_comic)
        finish_upload()
        return new_comic
    except (OSError, SQLAlchemyError):
        cancel_upload(saved_files)
        return None


def save_new_illustration(title, description, image):
    saved_files = []
    try:
        file_url = save_image(image, "illustrations")
        saved_files.append(file_url)
        new_illustration = Illustration(owner=g.user, title=title, description=description)
        new_illustration.image = IllustrationImage(file_url=file_url)
        db.session.add(new_illustration)
        finish_upload()
        return new_illustration
    except (OSError, SQLAlchemyError):
        cancel_upload(saved_files)
        return None


def save_next_chapter(target_comic, chapter_title, images):
    saved_files = []
    try:
        # comic.chapters sudah urut menurut nomor bab, dan komik selalu punya minimal 1 bab.
        next_number = target_comic.chapters[-1].chapter_number + 1
        new_chapter = Chapter(comic=target_comic, chapter_number=next_number, title=chapter_title)
        add_chapter_images(new_chapter, images, saved_files)
        db.session.add(new_chapter)
        finish_upload()
        return new_chapter
    except (OSError, SQLAlchemyError):
        cancel_upload(saved_files)
        return None


def add_chapter_images(chapter, images, saved_files):
    for position, image in enumerate(images, start=1):
        file_url = save_image(image, "chapters")
        saved_files.append(file_url)
        chapter.images.append(ComicImage(file_url=file_url, position=position))


def finish_upload():
    # Upload pertama yang berhasil menjadikan Reader sebagai Uploader, dalam commit yang sama.
    if g.user.role == UserRole.READER:
        g.user.role = UserRole.UPLOADER
    db.session.commit()


def cancel_upload(saved_files):
    db.session.rollback()
    delete_files(saved_files)
