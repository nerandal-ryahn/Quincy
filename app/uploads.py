"""Validasi dan penyimpanan file gambar. Dipakai semua jenis Upload (komik, bab, ilustrasi)."""

import os
import uuid

from flask import current_app
from PIL import Image

# Semua batas ada di sini supaya gampang diubah (business-rules.md bagian 3).
MB = 1024 * 1024
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg"}
MAX_COVER_SIZE = 2 * MB
MAX_CHAPTER_IMAGE_SIZE = 5 * MB
MAX_ILLUSTRATION_SIZE = 10 * MB
MAX_TOTAL_UPLOAD_SIZE = 40 * MB
MAX_IMAGES_PER_CHAPTER = 20


def has_file(file):
    # Input file yang tidak diisi tetap terkirim, tapi nama filenya kosong.
    return file is not None and file.filename != ""


def get_extension(file):
    return os.path.splitext(file.filename)[1].lower()


def get_size(file):
    file.stream.seek(0, os.SEEK_END)
    size = file.stream.tell()
    file.stream.seek(0)
    return size


def validate_image(file, max_size, label):
    """Cek ekstensi, ukuran, lalu isi file. Kembalikan pesan error, atau None kalau aman."""
    if get_extension(file) not in ALLOWED_EXTENSIONS:
        return f"{label}: format harus PNG, JPG, atau JPEG."
    if get_size(file) > max_size:
        return f"{label}: ukuran maksimal {max_size // MB} MB."

    try:
        # Image.open membaca isi file asli, jadi file .php yang diganti nama jadi .jpg tetap ketahuan.
        # Perlindungan "gambar bom" bawaan Pillow tetap aktif di sini.
        with Image.open(file.stream) as image:
            real_format = image.format
            image.verify()
    except Exception:  # Pillow melempar berbagai jenis error untuk file rusak; semuanya berarti ditolak
        return f"{label}: file rusak atau bukan gambar."
    finally:
        file.stream.seek(0)  # kembalikan ke awal supaya file bisa disimpan utuh

    if real_format not in ("PNG", "JPEG"):
        return f"{label}: format harus PNG, JPG, atau JPEG."
    return None


def save_image(file, folder):
    """Simpan file dengan nama acak. Kembalikan path relatif terhadap folder static."""
    # Nama asli dari user tidak dipakai sama sekali; ekstensinya sudah lolos daftar di atas.
    relative_path = f"uploads/{folder}/{uuid.uuid4()}{get_extension(file)}"
    full_path = os.path.join(current_app.static_folder, relative_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    file.save(full_path)
    return relative_path


def delete_files(relative_paths):
    """Hapus file dari disk. Gagal hapus tidak menggagalkan request, cukup dicatat di log server."""
    for relative_path in relative_paths:
        try:
            os.remove(os.path.join(current_app.static_folder, relative_path))
        except FileNotFoundError:
            pass
        except OSError:
            # Data di database sudah beres; file yang tertinggal dicatat supaya bisa dibersihkan manual.
            current_app.logger.warning("Gagal menghapus file %s", relative_path, exc_info=True)
