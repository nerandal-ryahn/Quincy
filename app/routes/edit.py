"""Kelola karya oleh pemilik atau Admin: Edit info karya, Edit isi bab komik, dan Delete karya.

Form Edit dikirim lewat static/js/upload.js (fetch), sama seperti Upload, jadi balasan POST-nya JSON.
Delete memakai form POST biasa.
"""

from flask import Blueprint, abort, flash, g, jsonify, redirect, render_template, request, url_for
from sqlalchemy.exc import SQLAlchemyError

from app.accounts import login_required
from app.models import Chapter, ComicImage, UserRole, Work, db
from app.routes.read import chapter_url, work_url
from app.routes.upload import cancel_upload, get_files, read_novel_chapter, validate_work_info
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

bp = Blueprint("edit", __name__)

SAVE_FAILED_MESSAGE = "Perubahan gagal disimpan karena ada gangguan saat menyimpan. Coba lagi."


def get_editable_work(work_id, model=Work):
    """Karya tidak ada -> 404. Bukan pemilik dan bukan Admin -> 403 (business-rules.md bagian 4)."""
    work = db.get_or_404(model, work_id)
    if work.owner_id != g.user.id and g.user.role != UserRole.ADMIN:
        abort(403)
    return work


@bp.route("/works/<work_id>/edit", methods=["GET", "POST"])
@login_required
def edit_work(work_id):
    work = get_editable_work(work_id)
    has_cover = work.type in ("comic", "novel")
    if request.method == "GET":
        # Komik dan novel memakai form yang sama (info + sampul + daftar bab untuk diedit).
        template = "edit/comic.html" if has_cover else "edit/illustration.html"
        return render_template(template, work=work, max_total=MAX_TOTAL_UPLOAD_SIZE)

    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    # Komik/novel bisa ganti sampul, ilustrasi bisa ganti gambarnya. Input kosong = file lama tetap dipakai.
    field, max_size, label, folder = (
        ("cover", MAX_COVER_SIZE, "Sampul", "covers")
        if has_cover
        else ("image", MAX_ILLUSTRATION_SIZE, "Gambar ilustrasi", "illustrations")
    )
    new_file = request.files.get(field)

    errors = validate_work_info(title, description)
    if has_file(new_file):
        error = validate_image(new_file, max_size, label)
        if error:
            errors[field] = error
    if errors:
        return jsonify(errors=errors), 400

    saved_files = []
    old_file = None
    try:
        if has_file(new_file):
            new_path = save_image(new_file, folder)
            saved_files.append(new_path)
            if has_cover:
                old_file = work.cover_url
                work.cover_url = new_path
            else:
                old_file = work.image.file_url
                work.image.file_url = new_path
        work.title = title
        work.description = description
        db.session.commit()  # published_at dan pemilik sengaja tidak disentuh
    except (OSError, SQLAlchemyError):
        cancel_upload(saved_files)
        return jsonify(message=SAVE_FAILED_MESSAGE), 500

    # File lama dihapus SETELAH commit berhasil, supaya karya tidak pernah kehilangan gambar.
    if old_file:
        delete_files([old_file])
    flash(f'Perubahan pada "{work.title}" berhasil disimpan.', "success")
    return jsonify(redirect=work_url(work))


@bp.route("/works/<work_id>/chapters/<int:chapter_number>/edit", methods=["GET", "POST"])
@login_required
def edit_chapter(work_id, chapter_number):
    work = get_editable_work(work_id)
    chapter = Chapter.query.filter_by(work_id=work.id, chapter_number=chapter_number).first()
    if chapter is None:  # termasuk ilustrasi, yang memang tidak punya bab
        abort(404)
    if work.type == "novel":
        return edit_novel_chapter(work, chapter)

    comic = work
    if request.method == "GET":
        existing_images = [
            {"id": image.id, "url": url_for("static", filename=image.file_url)} for image in chapter.images
        ]
        return render_template(
            "edit/chapter.html",
            comic=comic,
            chapter=chapter,
            existing_images=existing_images,
            max_total=MAX_TOTAL_UPLOAD_SIZE,
        )

    chapter_title = request.form.get("chapter_title", "").strip()
    # order = susunan akhir dari upload.js, contoh ["id-lama-2", "new", "id-lama-1"].
    # "new" diisi berurutan oleh file di field "images".
    order = request.form.getlist("order")
    new_images = get_files("images")

    errors = validate_chapter_edit(chapter, chapter_title, order, new_images)
    if errors:
        return jsonify(errors=errors), 400

    current = {image.id: image.file_url for image in chapter.images}
    removed_files = [path for image_id, path in current.items() if image_id not in order]
    saved_files = []
    try:
        new_files = iter(new_images)
        final_paths = []
        for item in order:
            if item == "new":
                path = save_image(next(new_files), "chapters")
                saved_files.append(path)
                final_paths.append(path)
            else:
                final_paths.append(current[item])

        # Baris gambar dibuat ulang dari awal. Menukar posisi satu per satu akan bentrok
        # dengan aturan unik (bab, posisi) di database.
        chapter.images.clear()
        db.session.flush()
        for position, path in enumerate(final_paths, start=1):
            chapter.images.append(ComicImage(file_url=path, position=position))
        chapter.title = chapter_title
        db.session.commit()
    except (OSError, SQLAlchemyError):
        cancel_upload(saved_files)
        return jsonify(message=SAVE_FAILED_MESSAGE), 500

    delete_files(removed_files)  # setelah commit, sama seperti edit_work
    flash(f"Bab {chapter.chapter_number} berhasil diperbarui.", "success")
    return jsonify(redirect=chapter_url(chapter))


def edit_novel_chapter(novel, chapter):
    """Edit judul dan isi satu bab novel. Isi baru boleh diketik ulang atau dari file .txt."""
    if request.method == "GET":
        return render_template("edit/novel_chapter.html", novel=novel, chapter=chapter, max_total=MAX_TOTAL_UPLOAD_SIZE)

    errors = {}
    chapter_title, content = read_novel_chapter(errors)
    if errors:
        return jsonify(errors=errors), 400
    try:
        chapter.title = chapter_title
        chapter.content = content
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify(message=SAVE_FAILED_MESSAGE), 500

    flash(f"Bab {chapter.chapter_number} berhasil diperbarui.", "success")
    return jsonify(redirect=chapter_url(chapter))


@bp.route("/works/<work_id>/delete", methods=["POST"])
@login_required
def delete_work(work_id):
    work = get_editable_work(work_id)
    title = work.title
    files = get_work_files(work)  # dikumpulkan sebelum datanya hilang

    try:
        # Cascade di models.py ikut menghapus bab, data gambar, Comment, Like, dan Report.
        db.session.delete(work)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash(f'Karya "{title}" gagal dihapus karena ada gangguan di server. Coba lagi.')
        return redirect(work_url(work))

    # Database dulu, baru file (sequence-delete.md). Role Uploader sengaja tidak dikembalikan ke Reader.
    delete_files(files)
    flash(f'Karya "{title}" berhasil dihapus.', "success")
    return redirect(url_for("main.index"))


def get_work_files(work):
    if work.type == "comic":
        return [work.cover_url] + [image.file_url for chapter in work.chapters for image in chapter.images]
    if work.type == "novel":
        return [work.cover_url]  # isi bab novel ada di database, bukan file
    return [work.image.file_url]


def validate_chapter_edit(chapter, chapter_title, order, new_images):
    errors = {}
    if not 1 <= len(chapter_title) <= 100:
        errors["chapter_title"] = "Judul bab wajib diisi, maksimal 100 karakter."

    current_ids = {image.id for image in chapter.images}
    kept_ids = [item for item in order if item != "new"]
    # Susunan dari browser tidak dipercaya begitu saja: ID harus milik bab ini, tidak dobel,
    # dan jumlah "new" harus sama dengan jumlah file yang dikirim.
    if (
        order.count("new") != len(new_images)
        or not set(kept_ids) <= current_ids
        or len(set(kept_ids)) != len(kept_ids)
    ):
        errors["images"] = "Susunan gambar tidak valid. Muat ulang halaman lalu coba lagi."
    elif not 1 <= len(order) <= MAX_IMAGES_PER_CHAPTER:
        errors["images"] = f"Bab harus berisi 1-{MAX_IMAGES_PER_CHAPTER} gambar."
    else:
        for number, image in enumerate(new_images, start=1):
            error = validate_image(image, MAX_CHAPTER_IMAGE_SIZE, f"Gambar baru ke-{number} ({image.filename})")
            if error:
                errors["images"] = error
                break
    return errors
