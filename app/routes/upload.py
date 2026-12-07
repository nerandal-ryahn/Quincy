from flask import Blueprint, abort, flash, g, jsonify, render_template, request, url_for
from sqlalchemy.exc import SQLAlchemyError

from app.accounts import role_required
from app.models import Chapter, Comic, ComicImage, Illustration, IllustrationImage, Novel, UserRole, db
from app.uploads import (
    MAX_CHAPTER_IMAGE_SIZE,
    MAX_CHAPTER_TEXT_LENGTH,
    MAX_COVER_SIZE,
    MAX_ILLUSTRATION_SIZE,
    MAX_IMAGES_PER_CHAPTER,
    MAX_TOTAL_UPLOAD_SIZE,
    delete_files,
    has_file,
    read_text_file,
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
    validate_cover(cover, errors)
    if errors:
        return jsonify(errors=errors), 400

    new_comic = save_new_comic(title, description, chapter_title, cover, images)
    if new_comic is None:
        return jsonify(message=SAVE_FAILED_MESSAGE), 500

    flash(f'Komik "{new_comic.title}" berhasil diunggah.', "success")
    return jsonify(redirect=url_for("read.comic_detail", comic_id=new_comic.id))


@bp.route("/novel", methods=["GET", "POST"])
@can_upload
def novel():
    if request.method == "GET":
        return render_template("upload/novel.html", max_total=MAX_TOTAL_UPLOAD_SIZE)

    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    cover = request.files.get("cover")

    errors = validate_work_info(title, description)
    chapter_title, content = read_novel_chapter(errors)
    validate_cover(cover, errors)
    if errors:
        return jsonify(errors=errors), 400

    new_novel = save_new_novel(title, description, cover, chapter_title, content)
    if new_novel is None:
        return jsonify(message=SAVE_FAILED_MESSAGE), 500

    flash(f'Novel "{new_novel.title}" berhasil diunggah.', "success")
    return jsonify(redirect=url_for("read.novel_detail", novel_id=new_novel.id))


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
            get_own_work(Comic, selected_id)  # 404/403 kalau komik tidak ada atau bukan milik sendiri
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
    target_comic = get_own_work(Comic, comic_id) if comic_id else None
    errors = validate_chapter(chapter_title, images)
    if target_comic is None:
        errors["comic_id"] = "Pilih komik terlebih dahulu."
    if errors:
        return jsonify(errors=errors), 400

    new_chapter = save_next_chapter(target_comic, chapter_title, images=images)
    if new_chapter is None:
        return jsonify(message=SAVE_FAILED_MESSAGE), 500

    flash(f'Bab {new_chapter.chapter_number} "{new_chapter.title}" berhasil diunggah.', "success")
    return jsonify(redirect=url_for("read.comic_detail", comic_id=target_comic.id))


@bp.route("/novel-chapter", methods=["GET", "POST"])
@role_required(UserRole.UPLOADER)  # sama seperti bab komik: butuh novel yang sudah ada
def novel_chapter():
    if request.method == "GET":
        selected_id = request.args.get("novel", "")
        if selected_id:
            get_own_work(Novel, selected_id)
        my_novels = Novel.query.filter_by(owner_id=g.user.id).order_by(Novel.title).all()
        return render_template(
            "upload/novel_chapter.html", novels=my_novels, selected_id=selected_id, max_total=MAX_TOTAL_UPLOAD_SIZE
        )

    novel_id = request.form.get("novel_id", "")
    target_novel = get_own_work(Novel, novel_id) if novel_id else None
    errors = {}
    chapter_title, content = read_novel_chapter(errors)
    if target_novel is None:
        errors["novel_id"] = "Pilih novel terlebih dahulu."
    if errors:
        return jsonify(errors=errors), 400

    new_chapter = save_next_chapter(target_novel, chapter_title, content=content)
    if new_chapter is None:
        return jsonify(message=SAVE_FAILED_MESSAGE), 500

    flash(f'Bab {new_chapter.chapter_number} "{new_chapter.title}" berhasil diunggah.', "success")
    return jsonify(redirect=url_for("read.novel_detail", novel_id=target_novel.id))


# ---------- Bantuan: ambil data dan validasi ----------


def get_files(field_name):
    return [f for f in request.files.getlist(field_name) if has_file(f)]


def get_own_work(model, work_id):
    """Ambil komik/novel milik user yang login. Tidak ada (atau jenisnya beda) -> 404, milik orang lain -> 403."""
    found = db.session.get(model, work_id)
    if found is None:
        abort(404)
    if found.owner_id != g.user.id:
        abort(403)
    return found


def validate_cover(cover, errors):
    """Sampul wajib saat membuat komik/novel baru. Kesalahan ditambahkan ke errors."""
    if not has_file(cover):
        errors["cover"] = "Sampul wajib dipilih."
    else:
        error = validate_image(cover, MAX_COVER_SIZE, "Sampul")
        if error:
            errors["cover"] = error


def read_novel_chapter(errors):
    """Judul + isi bab novel dari form. Isi diketik di kotak teks ATAU dari file .txt, tidak boleh keduanya.

    Hasil: (judul bab, isi bab). Kesalahan ditambahkan ke errors. Dipakai Upload dan Edit bab novel.
    """
    chapter_title = request.form.get("chapter_title", "").strip()
    if not 1 <= len(chapter_title) <= 100:
        errors["chapter_title"] = "Judul bab wajib diisi, maksimal 100 karakter."

    # Baris baru dari browser (\r\n) disamakan jadi \n supaya hitungan karakter adil.
    content = request.form.get("content", "").replace("\r\n", "\n").strip()
    text_file = request.files.get("content_file")
    if has_file(text_file):
        if content:
            errors["content"] = "Pilih salah satu: ketik isi bab di kotak teks atau pilih file .txt, jangan keduanya."
            return chapter_title, content
        content, error = read_text_file(text_file)
        if error:
            errors["content"] = error
            return chapter_title, ""
    if not 1 <= len(content) <= MAX_CHAPTER_TEXT_LENGTH:
        errors["content"] = f"Isi bab wajib diisi, maksimal {MAX_CHAPTER_TEXT_LENGTH:,} karakter.".replace(",", ".")
    return chapter_title, content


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
        new_chapter = Chapter(work=new_comic, chapter_number=1, title=chapter_title)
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


def save_new_novel(title, description, cover, chapter_title, content):
    saved_files = []
    try:
        cover_url = save_image(cover, "covers")
        saved_files.append(cover_url)
        new_novel = Novel(owner=g.user, title=title, description=description, cover_url=cover_url)
        Chapter(work=new_novel, chapter_number=1, title=chapter_title, content=content)
        db.session.add(new_novel)
        finish_upload()
        return new_novel
    except (OSError, SQLAlchemyError):
        cancel_upload(saved_files)
        return None


def save_next_chapter(target_work, chapter_title, images=(), content=None):
    """Bab lanjutan komik (images) atau novel (content)."""
    saved_files = []
    try:
        # work.chapters sudah urut menurut nomor bab, dan komik/novel selalu punya minimal 1 bab.
        next_number = target_work.chapters[-1].chapter_number + 1
        new_chapter = Chapter(work=target_work, chapter_number=next_number, title=chapter_title, content=content)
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
