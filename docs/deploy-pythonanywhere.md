# Panduan Deploy Quincy ke PythonAnywhere (untuk pemula)

Hasil akhirnya: Quincy bisa dibuka dari mana saja di `https://<username-pa>.pythonanywhere.com`.

Panduan ini ditulis untuk pemula. Ikuti urutannya dari atas ke bawah, **jangan loncat**. Setiap langkah memberi tahu kamu **di mana** harus bekerja dan **tombol apa** yang diklik.

Keterangan yang dipakai di panduan ini:
- `<username-pa>` = username akun PythonAnywhere kamu (contoh: `nara123`).
- `<username-github>` = username akun GitHub kamu.
- Tulisan seperti `Consoles` dan `Add a new web app` adalah tulisan di layar PythonAnywhere. Kalau tampilannya sedikit berbeda, cari tulisan yang mirip.

---

## Peta: kamu akan bekerja di 3 tempat

| Tempat | Dipakai untuk | Langkah |
|--------|---------------|---------|
| **VS Code** (terminal bawaan) | Mengirim kode dari laptop ke GitHub | 1 |
| **Browser** → github.com | Membuat repo kosong | 1 |
| **Browser** → pythonanywhere.com | Semua langkah lain (server) | 2 – 10 |

**Pertanyaan: bisa pakai terminal bawaan VS Code?**
- **Bisa** untuk langkah 1 (perintah `git`) karena itu jalan di laptopmu.
- **Tidak bisa** untuk langkah 3 ke atas. Perintah untuk server PythonAnywhere harus dijalankan di **Consoles** di browser. VS Code tidak tersambung ke server PythonAnywhere.

---

## Langkah 0: Siapkan akun

1. Punya akun **GitHub**. Kalau belum, daftar di github.com.
2. Daftar akun **PythonAnywhere** di pythonanywhere.com lalu pilih paket **Beginner** (gratis).
   - Username yang kamu pilih akan muncul di alamat web dan di jalur folder (`/home/<username-pa>/`). Pilih dengan hati-hati.
3. Catat dua username: `<username-pa>` dan `<username-github>`.

---

## Langkah 1: Kirim kode ke GitHub (lewat VS Code)

PythonAnywhere mengambil kode dari GitHub. Jadi kode di laptop harus sudah ada di GitHub dulu.

### 1a. Cek apakah repo sudah tersambung
1. Buka folder proyek di VS Code (`d:\Obsidian\Perseverance\Web quincy`).
2. Buka terminal bawaan VS Code: menu **Terminal → New Terminal** (atau tekan `` Ctrl+` ``).
3. Ketik perintah ini lalu tekan **Enter**:

```bash
git remote -v
```

- Kalau **kosong** (tidak ada tulisan apa-apa), lanjut ke 1b.
- Kalau sudah ada alamat `https://github.com/...`, repo sudah tersambung. Lompat ke 1c.

### 1b. Buat repo kosong di GitHub
1. Buka github.com dan login.
2. Klik tombol **+** di pojok kanan atas, lalu pilih **New repository**.
3. Isi **Repository name** dengan `web-komik`.
4. Pilih **Public**.
5. **Jangan** centang "Add a README", ".gitignore", atau "license". File itu sudah ada di laptop, dan centang ini membuat konflik saat dikirim.
6. Klik **Create repository**. Biarkan halaman ini terbuka.

### 1c. Simpan semua perubahan (commit)
Di terminal VS Code, jalankan satu per satu:

```bash
git status
git add .
git commit -m "Siap deploy ke PythonAnywhere"
```

- `git status` menampilkan file yang berubah. Ini hanya melihat, belum mengubah apa-apa.
- `git add .` menandai semua perubahan untuk disimpan.
- `git commit` menyimpan perubahan itu sebagai satu titik di riwayat Git.
- File `.env`, `instance/`, dan `app/static/uploads/` **tidak ikut** karena sudah ada di `.gitignore`. Jangan dipaksa masuk.

> **Penting:** kode yang belum di-commit **tidak akan** ikut ke PythonAnywhere. Setiap kali mengubah kode, ulangi commit lalu push (lihat bagian "Update").

### 1d. Hubungkan ke GitHub lalu kirim (push)
Repo di laptop bernama cabang `master`, sedangkan GitHub memakai cabang `main`. Jalankan:

```bash
git remote add origin https://github.com/<username-github>/web-komik.git
git branch -M main
git push -u origin main
```

- `git remote add` memberi tahu Git alamat repo GitHub.
- `git branch -M main` mengganti nama cabang lokal menjadi `main`.
- `git push` mengirim kode ke GitHub. Saat pertama kali, VS Code atau Git bisa membuka jendela login GitHub. Ikuti saja.

**Cek hasilnya:** refresh halaman repo di GitHub. Kamu harus melihat folder `app`, file `run.py`, dan `requirements.txt`. Pastikan **tidak ada** file `.env`.

---

## Langkah 2: Buka Bash Console di PythonAnywhere

1. Login di pythonanywhere.com. Kamu masuk ke **Dashboard**.
2. Lihat menu di bagian atas halaman: **Dashboard, Consoles, Files, Web, Databases, Tasks**.
3. Klik **Consoles**.
4. Di bagian **Start a new console**, klik **Bash**.
5. Muncul layar hitam dengan tulisan seperti `nama-kamu@ssh:~$`. Ini tempat **semua perintah** di panduan ini dijalankan (sampai langkah 6).

**Tips memakai console:**
- Ketik perintah lalu tekan **Enter**. Tunggu sampai muncul tanda `$` lagi sebelum mengetik perintah berikutnya.
- Menempel (paste): coba **Ctrl+Shift+V** atau klik kanan lalu **Paste**. Ctrl+V biasa kadang tidak jalan di console.
- Kalau muncul `command not found`, berarti ada salah ketik. Ketik ulang.
- Kalau console tertutup atau tampak macet, buka ulang dari **Consoles**. Tidak ada yang rusak.

---

## Langkah 3: Ambil kode dari GitHub (di Bash Console)

```bash
cd ~
git clone https://github.com/<username-github>/web-komik.git
cd web-komik
ls
```

- `cd ~` pindah ke folder home kamu di server.
- `git clone` men-download seluruh kode dari GitHub.
- `ls` menampilkan isi folder. Kamu harus melihat `app`, `run.py`, dan `requirements.txt`.

Kalau `git clone` gagal dengan pesan "not found", periksa lagi `<username-github>` dan pastikan repo bernama `web-komik` sudah dibuat dan Public (langkah 1b).

---

## Langkah 4: Buat virtualenv dan pasang library (di Bash Console)

**Virtualenv** adalah "kotak" tempat library Quincy disimpan, terpisah dari server. Ini standar di Python.

```bash
mkvirtualenv --python=/usr/bin/python3.13 quincy-venv
```

- Setelah berhasil, di awal baris muncul `(quincy-venv)`. Itu tanda virtualenv aktif. **Selama tanda ini ada**, perintah `pip` dan `flask` benar.
- Kalau `(quincy-venv)` hilang (misal setelah console dibuka ulang), aktifkan lagi dengan `workon quincy-venv`.
- Catat path virtualenv ini untuk langkah 7: `/home/<username-pa>/.virtualenvs/quincy-venv`

Lanjutkan dengan memasang library:

```bash
cd ~/web-komik
pip install -r requirements.txt
```

Tunggu 1–3 menit. Selesai kalau muncul `$` lagi tanpa tulisan `ERROR` di bagian akhir.

**Kalau error `/usr/bin/python3.13: No such file`:**
1. Jalankan `ls /usr/bin/python3*` untuk melihat versi yang tersedia.
2. Pakai versi tertinggi yang ada (minimal 3.10, karena Pillow membutuhkannya).
3. **Catat versinya**. Versi ini harus sama dengan yang dipilih di langkah 7.

---

## Langkah 5: Buat file `.env` (rahasia server)

File `.env` menyimpan **SECRET_KEY**, yaitu kunci rahasia untuk keamanan Login. File ini **tidak** ada di GitHub, dan harus dibuat langsung di server.

Di Bash Console, pastikan kamu ada di `~/web-komik`, lalu jalankan:

```bash
cd ~/web-komik
python -c "import secrets; print('SECRET_KEY=' + secrets.token_hex(32))" > .env
echo "SESSION_COOKIE_SECURE=1" >> .env
cat .env
```

- Baris pertama membuat kunci acak dan menyimpannya di `.env`.
- Baris kedua menambah `SESSION_COOKIE_SECURE=1`. Ini membuat cookie Login hanya dikirim lewat HTTPS. **Jangan** pakai baris ini di laptop, karena Login tidak akan tersimpan di `http://127.0.0.1`.
- `cat .env` menampilkan isinya. Harus ada **2 baris**.

> **Jangan** menyalin isi `.env` ke chat, GitHub, atau tempat lain. Kunci ini rahasia.

---

## Langkah 6: Buat database dan akun Admin (di Bash Console)

Database akan dibuat otomatis di `~/web-komik/instance/quincy.db`. Akun Admin harus dibuat lewat perintah ini, karena tidak bisa lewat Sign Up.

```bash
flask --app run create-admin
```

Perintah ini akan bertanya satu per satu:
1. **Username**: nama yang tampil di web.
2. **Email kampus**: harus format `<NIM 12 digit>@mhs.uin-antasari.ac.id`.
3. **Password**: diketik dua kali. Karakter **tidak terlihat** saat mengetik. Itu normal.

Kalau berhasil, muncul tulisan `Akun Admin '...' berhasil dibuat.`

**Opsional, untuk data contoh (demo):**

```bash
flask --app run seed-demo
```

Perintah ini meminta satu password untuk semua akun demo. Pakai password yang **tidak mudah ditebak**, karena web ini bisa dibuka siapa saja.

Cek bahwa database sudah ada:

```bash
ls instance
```

Harus muncul `quincy.db`.

> **Sudah terlanjur menjalankan `seed-demo`?** Hapus datanya sebelum web dibuka untuk umum. Lihat bagian **"Hapus data demo"** di bawah.

---

## Langkah 7: Buat web app (di tab Web)

Sekarang kembali ke browser, bukan console.

1. Klik tab **Web** di menu atas.
2. Klik **Add a new web app**.
3. Domain akan terisi otomatis `<username-pa>.pythonanywhere.com`. Klik **Next**.
4. Pilih **Manual configuration**. **Jangan** pilih "Flask", karena Quincy punya susunan folder sendiri.
5. Pilih **versi Python yang sama** dengan yang dipakai di langkah 4 (misalnya 3.13). Klik **Next**.
6. Web app selesai dibuat dan halaman pengaturannya terbuka.

Di halaman pengaturan itu, cari bagian-bagian ini:

- **Code → Source code**: isi dengan `/home/<username-pa>/web-komik`. Lalu klik tanda centang di sebelahnya, atau tekan Enter.
- **Code → Virtualenv**: isi dengan `/home/<username-pa>/.virtualenvs/quincy-venv`. Lalu klik tanda centang, atau tekan Enter.
  - Isi dengan **path lengkap** seperti ini, bukan hanya `quincy-venv`. Ini cara paling aman.
- **Code → WSGI configuration file**: ini link. Klik di langkah 8.
- **Static files**: di langkah 9.

---

## Langkah 8: Isi WSGI configuration file

WSGI adalah "pintu masuk" yang memberi tahu server cara menjalankan Quincy.

1. Di tab **Web**, bagian **Code**, klik link **WSGI configuration file**. Editor terbuka.
2. Tekan **Ctrl+A** lalu **Delete** untuk menghapus semua isi file.
3. Salin kode berikut, lalu tempel (paste) di editor. **Ganti** `<username-pa>` dengan username kamu:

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

4. Klik **Save** (biasanya di pojok kanan atas editor).
5. Kembali ke tab **Web** (klik nama web app atau tab Web di menu atas).

**Penjelasan singkat kode di atas:**
- Baris `path = ...` memberi tahu server di folder mana kode Quincy berada.
- `load_dotenv` membaca file `.env` (SECRET_KEY) sebelum aplikasi dijalankan.
- `from run import app` mengambil aplikasi Quincy dari `run.py`.

**Awas:** kalau editor menambah indentasi (spasi) sendiri, pastikan baris di bawah `if path ...` hanya menjorok 4 spasi, tidak lebih.

---

## Langkah 9: Atur Static files

Bagian **Static files** memberi tahu server untuk menyajikan CSS, JavaScript, dan gambar secara langsung. Ini membuat web lebih cepat.

Di bagian **Static files**, klik **Enter URL** lalu isi:

| Kolom | Isi |
|-------|-----|
| URL | `/static/` |
| Directory | `/home/<username-pa>/web-komik/app/static/` |

Klik tanda centang di setiap baris setelah mengisi.

---

## Langkah 10: Nyalakan HTTPS lalu Reload

1. Di tab **Web**, cari pilihan **Force HTTPS**. Kalau ada, nyalakan. (Biasanya sudah aktif secara default.)
2. Scroll ke bagian paling atas halaman.
3. Klik tombol hijau **Reload** (di samping nama domain `<username-pa>.pythonanywhere.com`).
4. Tunggu 10–20 detik.
5. Buka `https://<username-pa>.pythonanywhere.com` di browser.

**Berhasil kalau:**
- Halaman beranda Quincy tampil.
- Gambar dan tampilan (CSS) tampil dengan benar.
- Login dengan akun Admin dari langkah 6 berhasil.

---

## Kalau ada error: baca Error log

1. Tab **Web**, lalu scroll ke bagian **Log files**.
2. Klik **Error log**.
3. Lihat baris **paling bawah**. Baris itu biasanya memberi tahu penyebabnya.

| Pesan error (contoh) | Penyebab dan cara memperbaikinya |
|----------------------|----------------------------------|
| `SECRET_KEY belum diisi` | File `.env` tidak ada atau salah tempat. Cek dengan `cat ~/web-komik/.env` di Bash Console (langkah 5). |
| `ModuleNotFoundError` | Virtualenv belum dipasang di tab Web, atau `pip install` (langkah 4) belum selesai. Cek isian **Virtualenv** di langkah 7. |
| Login berhasil tapi selalu logout | Cookie tidak tersimpan. Pastikan `SESSION_COOKIE_SECURE=1` ada di `.env` dan kamu membuka lewat `https://`. |
| CSS atau gambar tidak muncul | Isian **Static files** salah (langkah 9). Cek ulang URL dan Directory. |
| Halaman "Something went wrong" tanpa keterangan | Lihat Error log. Hampir selalu ada penjelasan di sana. |
| Upload gagal, atau error "disk full" | Ruang penyimpanan 512 MB penuh. Cek di tab **Files** dan hapus file yang tidak perlu. |

Kalau error-nya tidak ada di tabel ini, salin **baris error terakhir** dan minta bantuan. Jangan salin isi `.env`.

Setelah mengubah **WSGI file**, **Virtualenv**, atau **Static files**, selalu klik **Reload** lagi.

---

## Update setelah ada perubahan kode

**Di laptop (VS Code terminal):**

```bash
git add .
git commit -m "Pesan singkat perubahanmu"
git push
```

**Di Bash Console PythonAnywhere:**

```bash
cd ~/web-komik
git pull
workon quincy-venv
pip install -r requirements.txt
```

- `git pull` mengambil perubahan dari GitHub.
- `pip install` hanya perlu kalau `requirements.txt` berubah. Menjalankannya tetap aman.
- Kalau `git pull` menampilkan error soal perubahan yang bentrok, **berhenti** dan minta bantuan. Jangan menghapus folder `web-komik`.

Lalu di tab **Web**, klik **Reload**.

**Aturan:** jangan mengedit kode langsung di server. Selalu ubah di laptop, commit, push, lalu pull di server. Kalau tidak, kode di laptop dan server jadi berbeda.

---

## Hapus data demo (sebelum publish)

Perintah `seed-demo` membuat 3 akun demo (`nara_demo`, `rani_demo`, `budi_demo`), 2 komik, 1 ilustrasi, Like, Comment, dan 1 laporan, lengkap dengan gambarnya. Semua itu dihapus dengan satu perintah:

```bash
cd ~/web-komik
git pull
workon quincy-venv
flask --app run unseed-demo
```

- Perintah ini bertanya `[y/N]`. Ketik `y` lalu **Enter** untuk melanjutkan. Tekan **Enter** saja (atau `n`) untuk membatalkan.
- Yang **dihapus**: akun demo, karya demo, Comment, Like, dan laporan dari akun demo, beserta file gambarnya.
- Yang **tidak disentuh**: akun Admin, akun asli, dan semua data milik akun asli.

Setelah itu klik **Reload** di tab **Web**.

**Catatan:**
- Perintah ini tidak bisa dibatalkan. Kalau ragu, buat cadangan dulu (bagian **Cadangan data** di bawah).
- Perintah `unseed-demo` harus sudah ada di kode server. Kalau `git pull` belum dijalankan, perintahnya tidak akan dikenali. Pastikan perubahannya sudah di-commit dan di-push dari laptop (lihat **Update setelah ada perubahan kode**).
- Setelah dihapus, `seed-demo` bisa dijalankan lagi kalau dibutuhkan.

## Cadangan data (backup)

Database (`instance/quincy.db`) dan gambar hasil upload (`app/static/uploads/`) **tidak ada di GitHub**. Kalau server rusak atau kamu membuat ulang web app, data ini hilang. Buat cadangan sebelum perubahan besar.

Di Bash Console:

```bash
cd ~
cp web-komik/instance/quincy.db quincy-backup.db
tar -czf backup-uploads.tar.gz web-komik/app/static/uploads
ls -lh quincy-backup.db backup-uploads.tar.gz
```

Lalu unduh dua file itu:
1. Klik tab **Files**.
2. Masuk ke folder home (`/home/<username-pa>/`).
3. Klik nama file, lalu pilih **Download**.

Setelah diunduh, **hapus** file cadangan dari server (klik file, lalu **Delete**). Ruang server hanya 512 MB, dan file cadangan ikut memakan tempat.

---

## Perpanjang web app gratis

Akun gratis membuat web app harus **diperpanjang** berkala. Di tab **Web**, cari tombol **Run until 3 months from today** (atau tulisan serupa). Klik tombol itu sebelum tanggal kedaluwarsa. Tanggalnya ada di halaman yang sama.

---

## Jangan

- Jangan jalankan `flask run --debug` di server. Itu hanya untuk laptop.
- Jangan commit `.env`, `instance/`, atau `app/static/uploads/`.
- Jangan membagikan isi `.env` atau password akun Admin.
- Jangan mengedit kode langsung di server. Ubah di laptop, lalu push dan pull.

---

## Glosarium singkat

- **Repo**: folder proyek yang disimpan di GitHub.
- **Commit**: menyimpan satu titik perubahan di Git (di laptop).
- **Push / Pull**: mengirim perubahan ke GitHub / mengambil perubahan dari GitHub.
- **Virtualenv**: kotak terpisah untuk library Python.
- **WSGI**: "pintu masuk" yang menghubungkan server dengan aplikasi Flask.
- **Reload**: memuat ulang web app supaya perubahan terbaca.
- **Console**: layar perintah (terminal) di browser PythonAnywhere.

---

## Catatan untuk pemilik proyek

Beberapa hal di panduan ini belum dicek langsung ke dokumentasi PythonAnywhere terbaru, jadi cek ulang saat setup:
- Nama tombol dan tab di PythonAnywhere (bisa berubah sewaktu-waktu).
- Aturan perpanjangan web app gratis.
- Versi Python yang tersedia di server (`/usr/bin/python3.13`).

---

**Terkait:** [Web quincy / README](../README.md)
