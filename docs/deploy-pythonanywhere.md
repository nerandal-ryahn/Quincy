# Deploy ke PythonAnywhere (akun gratis)

Hasil akhirnya: Quincy bisa dibuka dari mana saja di `https://<username-pa>.pythonanywhere.com`.
Di semua perintah di bawah, ganti `<username-pa>` dengan username PythonAnywhere-mu dan `<username-github>` dengan username GitHub pemilik repo.

## Yang perlu diketahui dulu (akun Beginner)
- Penyimpanan **512 MB** untuk semuanya: kode, virtualenv, database, dan gambar yang diupload. Satu kali Upload bisa sampai 40 MB, jadi pantau sisa ruang di tab **Files**.
- Satu web app, alamatnya `<username-pa>.pythonanywhere.com`.
- Web app gratis biasanya harus **diperpanjang berkala** lewat tombol di tab **Web**. Cek tanggal kedaluwarsanya di sana. (Belum terkonfirmasi dari dokumentasi resmi; cek ulang saat setup.)

## 1. Ambil kode
Buka tab **Consoles**, lalu **Bash**:

```bash
git clone https://github.com/<username-github>/web-komik.git
```

## 2. Buat virtualenv dan pasang library

```bash
mkvirtualenv --python=/usr/bin/python3.13 quincy-venv
cd ~/web-komik
pip install -r requirements.txt
```

Versi Python di sini **harus sama** dengan versi yang dipilih saat membuat web app di langkah 5. Kalau 3.13 tidak tersedia, pakai versi tertinggi yang ada (minimal 3.10, karena Pillow membutuhkannya).

## 3. Buat file `.env`
Masih di Bash, di folder `~/web-komik`:

```bash
python -c "import secrets; print('SECRET_KEY=' + secrets.token_hex(32))" > .env
echo "SESSION_COOKIE_SECURE=1" >> .env
```

`SESSION_COOKIE_SECURE=1` membuat cookie Login hanya dikirim lewat HTTPS. Jangan pakai baris ini di laptop (`http://127.0.0.1`), karena Login tidak akan tersimpan.

## 4. Buat akun Admin dan data demo

```bash
flask --app run create-admin
flask --app run seed-demo        # opsional, untuk demo
```

Database dibuat otomatis di `~/web-komik/instance/quincy.db`. Karena web ini bisa dibuka siapa saja, pakai password akun demo yang tidak gampang ditebak.

## 5. Buat web app
Buka tab **Web**, lalu **Add a new web app**:
1. Pilih **Manual configuration** (bukan "Flask"), lalu pilih Python yang sama dengan langkah 2.
2. Di bagian **Virtualenv**, isi `quincy-venv`.
3. Klik link **WSGI configuration file** (di bagian Code), hapus semua isinya, ganti dengan:

```python
import os
import sys

path = "/home/<username-pa>/web-komik"
if path not in sys.path:
    sys.path.insert(0, path)

# Server web tidak membaca .env sendiri (beda dengan perintah `flask`), jadi dimuat di sini.
from dotenv import load_dotenv
load_dotenv(os.path.join(path, ".env"))

from run import app as application
```

4. Di bagian **Static files**, tambahkan: URL `/static/`, Directory `/home/<username-pa>/web-komik/app/static/`. Dengan ini CSS, JS, dan gambar disajikan langsung oleh server, jadi lebih cepat.
5. Kalau ada pilihan **Force HTTPS**, nyalakan.
6. Klik **Reload** (tombol hijau di atas), lalu buka `https://<username-pa>.pythonanywhere.com`.

Kalau muncul halaman error, baca **Error log** (link di tab Web).

## Update setelah ada commit baru

```bash
cd ~/web-komik
git pull
workon quincy-venv
pip install -r requirements.txt   # hanya perlu kalau requirements.txt berubah
```

Lalu klik **Reload** di tab Web.

## Cadangan data
Database (`instance/quincy.db`) dan gambar (`app/static/uploads/`) tidak ada di GitHub. Untuk mencadangkan, unduh lewat tab **Files** sebelum menghapus atau membuat ulang web app.

## Jangan
- Jangan jalankan `flask run --debug` di server.
- Jangan commit `.env`, `instance/`, atau `app/static/uploads/`.
