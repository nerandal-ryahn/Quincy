"""Validasi dan penyimpanan file gambar. Dipakai semua jenis Upload (komik, bab, ilustrasi)."""

import os
import uuid

from flask import current_app
from PIL import Image, ImageOps

# Semua batas ada di sini supaya gampang diubah (business-rules.md bagian 3 dan 11).
MB = 1024 * 1024
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg"}
MAX_COVER_SIZE = 2 * MB
MAX_AVATAR_SIZE = 2 * MB
AVATAR_SIZE = 256  # foto profil disimpan 256x256 px: cukup tajam untuk bulatan terbesar (120 px) di layar HP
MAX_CHAPTER_IMAGE_SIZE = 5 * MB
MAX_ILLUSTRATION_SIZE = 10 * MB
MAX_TOTAL_UPLOAD_SIZE = 40 * MB
MAX_IMAGES_PER_CHAPTER = 20
MAX_CHAPTER_TEXT_LENGTH = 100_000  # karakter per bab novel
MAX_TEXT_FILE_SIZE = 1 * MB  # file .txt isi bab novel (100.000 karakter muat jauh di bawah 1 MB)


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


def read_text_file(file):
    """Baca file .txt isi bab novel. Hasil: (teks, pesan error atau None). File-nya tidak disimpan ke disk."""
    if get_extension(file) != ".txt":
        return "", "File isi bab harus berformat .txt."
    if get_size(file) > MAX_TEXT_FILE_SIZE:
        return "", f"File .txt maksimal {MAX_TEXT_FILE_SIZE // MB} MB."
    try:
        # utf-8-sig: tanda BOM yang biasa ditambahkan Notepad ikut dibuang.
        text = file.stream.read().decode("utf-8-sig")
    except UnicodeDecodeError:
        return "", "File .txt harus disimpan dengan encoding UTF-8."
    return text.replace("\r\n", "\n").replace("\r", "\n").strip(), None


def save_image(file, folder):
    """Simpan file dengan nama acak. Kembalikan path relatif terhadap folder static."""
    # Nama asli dari user tidak dipakai sama sekali; ekstensinya sudah lolos daftar di atas.
    relative_path = f"uploads/{folder}/{uuid.uuid4()}{get_extension(file)}"
    full_path = os.path.join(current_app.static_folder, relative_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    file.save(full_path)
    return relative_path


def save_avatar(file):
    """Simpan foto profil sebagai PNG persegi 256x256. Kembalikan path relatif terhadap folder static.

    Gambar digambar ulang (bukan disalin), jadi data tersembunyi seperti lokasi GPS dari kamera HP ikut terbuang.
    Biasanya browser sudah meng-crop gambarnya; fit() memotong bagian tengah kalau gambar dikirim tanpa crop.
    """
    with Image.open(file.stream) as image:
        image = ImageOps.exif_transpose(image)  # foto HP yang tersimpan miring diputar dulu
        square = ImageOps.fit(image.convert("RGBA"), (AVATAR_SIZE, AVATAR_SIZE), Image.Resampling.LANCZOS)
    relative_path = f"uploads/avatars/{uuid.uuid4()}.png"
    full_path = os.path.join(current_app.static_folder, relative_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    square.save(full_path, optimize=True)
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
