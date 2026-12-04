# Quincy

Web untuk membaca dan mengunggah **komik** dan **ilustrasi**, dibuat untuk mahasiswa UIN Antasari supaya calon komikus punya tempat memamerkan karya.

## Fitur

| Peran | Bisa apa |
|---|---|
| **Guest** (tanpa akun) | Lihat beranda, baca komik, lihat ilustrasi, Search |
| **Reader** (akun kampus) | Semua fitur Guest + Upload komik/ilustrasi, Like, Comment, Report, Delete comment sendiri |
| **Uploader** (Reader yang sudah pernah Upload) | Semua fitur Reader + Upload bab lanjutan, Edit dan Delete karya sendiri |
| **Admin** | Edit dan Delete semua karya, Delete semua comment, tangani laporan |

- Sign Up dan Login hanya untuk email kampus berformat `<NIM 12 digit>@mhs.uin-antasari.ac.id`.
- Komik: sampul + bab berisi 1-20 gambar. Ilustrasi: tepat 1 gambar. Format PNG, JPG, JPEG.
- Aturan lengkap ada di [docs/business-rules.md](docs/business-rules.md).

## Tech stack

Python, Flask, SQLite (Flask-SQLAlchemy), Jinja2, HTML/CSS/JavaScript biasa. Library lain: Flask-WTF (CSRF), Pillow (cek isi gambar), python-dotenv (baca `.env`).

## Menjalankan di laptop

Butuh Python 3.10 atau lebih baru (dikembangkan dengan Python 3.13).

```bash
git clone https://github.com/<username-github>/web-komik.git
cd web-komik
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Buat file `.env` di folder proyek (file ini **jangan di-commit**, sudah ada di `.gitignore`). Perintah ini menimpa `.env` yang sudah ada, jadi jalankan sekali saja:

```bash
python -c "import secrets; open('.env', 'w').write('SECRET_KEY=' + secrets.token_hex(32) + '\n')"
```

Jalankan:

```bash
flask --app run run --debug
```

Buka `http://127.0.0.1:5000`. Database SQLite dibuat otomatis di `instance/quincy.db`.

`--debug` hanya untuk laptop sendiri. Jangan dipakai di server yang bisa diakses orang lain.

## Membuat akun Admin

Admin tidak bisa dibuat lewat Sign Up. Jalankan:

```bash
flask --app run create-admin
```

Isi username, email kampus, dan password saat diminta. Admin Login lewat halaman Login biasa.

## Data contoh untuk demo

```bash
flask --app run seed-demo
```

Perintah ini membuat 3 akun dummy (NIM palsu `000000000001` sampai `000000000003`), 3 komik, 3 ilustrasi, beberapa Like dan Comment, serta 1 laporan untuk dicoba Admin. Gambarnya warna polos bertuliskan judul, dibuat otomatis. Password semua akun demo kamu tentukan sendiri saat diminta. Perintah ini menolak jalan kalau data demo sudah ada.

| Akun | Email | Peran |
|---|---|---|
| nara_demo | `000000000001@mhs.uin-antasari.ac.id` | Uploader |
| rani_demo | `000000000002@mhs.uin-antasari.ac.id` | Uploader |
| budi_demo | `000000000003@mhs.uin-antasari.ac.id` | Reader |

## Hosting

Panduan hosting gratis di PythonAnywhere: [docs/deploy-pythonanywhere.md](docs/deploy-pythonanywhere.md).

## Struktur folder

```
run.py              titik masuk aplikasi
app/
  __init__.py       create_app()
  models.py         tabel database
  routes/           route per fitur (auth, read, upload, edit, interactions, admin)
  templates/        halaman Jinja
  static/           CSS, JS, dan uploads/ (file karya, tidak di-commit)
instance/           database SQLite (tidak di-commit)
docs/               use case, sequence, aturan bisnis, roadmap, desain, checklist tes
```

## Dokumen

- [docs/use-case.md](docs/use-case.md): peran dan hak akses
- [docs/business-rules.md](docs/business-rules.md): aturan dan angka batas
- [docs/routes.md](docs/routes.md): daftar halaman dan URL
- [docs/test-checklist.md](docs/test-checklist.md): daftar tes keamanan dan fungsional

---

**Terkait:** [design / README](docs/design/README.md) · [deploy-pythonanywhere](docs/deploy-pythonanywhere.md) · [business-rules](docs/business-rules.md) · [routes](docs/routes.md) · [test-checklist](docs/test-checklist.md)
