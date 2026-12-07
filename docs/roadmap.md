# Roadmap Pengerjaan Quincy (2 Minggu)

Urutan kerja per fitur. Satu sesi kerja = satu blok di bawah. Kalau sebuah blok selesai lebih cepat, lanjut ke blok berikutnya (jangan loncat urutan, karena blok belakang bergantung pada blok depan).

## Aturan umum tiap sesi
1. Mulai dengan menyebut blok yang dikerjakan, contoh: "Kerjakan Blok 3 di `docs/roadmap.md`."
2. **Baca dokumen yang tercantum di blok itu dulu**, merangkum rencana singkat, baru coding.
3. Dependency baru (Flask-Login, Flask-WTF, Pillow, dst.) **ditanyakan dulu**, jangan diinstal diam-diam.
4. Selesai blok: jalankan app, tes manual semua poin "Selesai kalau", lalu commit.
5. Satu blok = satu commit (atau lebih), jangan campur dua blok dalam satu commit.

## Ringkasan

| Hari | Blok | Fitur |
|------|------|-------|
| 1 | 1 | Fondasi: setup proyek, model database, base template |
| 2 | 2 | Sign Up, Login, Log Out, aturan email kampus, role |
| 3–4 | 3 | Upload komik baru (bab pertama + sampul) |
| 5 | 4 | Upload ilustrasi dan Upload bab lanjutan |
| 6–7 | 5 | Beranda, baca komik, lihat ilustrasi |
| 8 | 6 | Search |
| 9 | 7 | Like dan Comment (termasuk Delete comment) |
| 10 | 8 | Edit karya |
| 11 | 9 | Delete karya, Report, halaman Admin |
| 12 | 10 | Gabung desain dari partner, rapikan tampilan responsif |
| 13 | 11 | Tes menyeluruh, keamanan, perbaikan bug |
| 14 | 12 | Cadangan waktu, README, persiapan demo/deploy |

Minggu 1 (hari 1–7) = sisi pembuat konten dan membaca. Minggu 2 (hari 8–14) = interaksi, moderasi, dan finishing.

---

## MINGGU 1

### Blok 1 — Fondasi (Hari 1)
**Baca:** `docs/database.md`, `docs/class-diagram.md`, `docs/business-rules.md`.

**Kerjakan:**
- Struktur folder (`app/`, `instance/`, `docs/`), `requirements.txt`, `run.py`, `create_app()`.
- Semua model sesuai `docs/database.md` (User, Work/Comic/Illustration, Chapter, ComicImage, IllustrationImage, Comment, Like, Report), `PRAGMA foreign_keys=ON`, `db.create_all()`.
- `base.html` (navbar, area pesan `Failed!`/`Success!`), CSS dasar, halaman beranda kosong.
- Perintah untuk membuat akun Admin secara manual (CLI command Flask).
- `.gitignore` (`instance/`, `static/uploads/`, `venv/`, `__pycache__/`).

**Selesai kalau:** `flask --app run run --debug` jalan, beranda kebuka, file database terbentuk, akun Admin bisa dibuat lewat command.

### Blok 2 — Auth (Hari 2)
**Baca:** `docs/sequence-auth.md`, `docs/business-rules.md` (aturan email), `docs/routes.md`.

**Kerjakan:** Sign Up, Login (dengan `?next`), Log Out (POST), validasi regex email kampus, hash password, session, decorator untuk halaman yang butuh login dan role. Navbar berubah sesuai status (Guest / sudah login).

**Tanya dulu:** Flask-Login, Flask-WTF (CSRF).

**Selesai kalau:** email non-kampus ditolak dengan pesan Indonesia, email duplikat ditolak, Login salah menampilkan `Failed!`, Log Out membersihkan session, halaman butuh-login mengarahkan Guest ke Login lalu kembali ke halaman tujuan.

### Blok 3 — Upload komik baru (Hari 3–4)
**Baca:** `docs/activity-upload.md`, `docs/sequence-upload.md`, `docs/business-rules.md` (batas file).

**Kerjakan:** form Upload komik (judul, deskripsi, sampul, 1–20 gambar bab pertama), pengurutan gambar oleh uploader, validasi (ukuran, format PNG/JPG/JPEG, isi file asli, total 40 MB), nama file UUID acak, simpan ke `static/uploads/`, role Reader berubah jadi Uploader setelah Upload pertama berhasil, pesan `Success!`/`Failed!` + Retry.

**Tanya dulu:** Pillow (untuk cek isi file).

**Selesai kalau:** semua batas ukuran/format/jumlah ditolak dengan benar, upload gagal di tengah tidak meninggalkan data setengah jadi, file asli muncul di folder uploads dengan nama acak.

> Blok ini paling berat. Kalau perlu, pecah jadi dua sesi: (a) form + validasi, (b) simpan file + database.

### Blok 4 — Upload ilustrasi dan bab lanjutan (Hari 5)
**Baca:** `docs/sequence-upload.md`, `docs/routes.md`.

**Kerjakan:** Upload ilustrasi (tepat 1 gambar, maks 10 MB, thumbnail = preview gambar itu sendiri), Upload bab lanjutan (nomor bab otomatis berikutnya, hanya untuk pemilik komik), pakai ulang fungsi validasi dari Blok 3.

**Selesai kalau:** ilustrasi tersimpan tanpa sampul terpisah, bab lanjutan hanya bisa dibuka pemilik komik (orang lain dapat 403).

### Blok 5 — Beranda, baca komik, lihat ilustrasi (Hari 6–7)
**Baca:** `docs/sequence-read.md`, `docs/routes.md`, `docs/design/README.md`.

**Kerjakan:** beranda (6 item per bagian: komik terbaru, ilustrasi terbaru), halaman detail komik + daftar bab, halaman baca bab (gambar berurutan, navigasi bab sebelumnya/berikutnya), halaman ilustrasi, 404 untuk ID tidak ada. Bisa diakses Guest.

**Selesai kalau:** Guest bisa membaca semua tanpa login, urutan gambar sesuai pilihan uploader, bab/karya tidak ada → 404 yang rapi.

---

## MINGGU 2

### Blok 6 — Search (Hari 8)
**Baca:** `docs/sequence-search.md`.

**Kerjakan:** kotak Search di navbar, `/search?q&type&page`, cari berdasarkan judul, filter Semua/Komik/Ilustrasi, 12 per halaman, tampilan "tidak ada hasil".

**Selesai kalau:** pencarian kosong, karakter aneh (`%`, `'`, `<script>`) tidak merusak halaman, paginasi bekerja.

### Blok 7 — Like dan Comment (Hari 9)
**Baca:** `docs/sequence-like.md`, `docs/sequence-comment.md`.

**Kerjakan:** Like (toggle, satu orang satu Like per karya, jumlah tampil), Comment (1–500 karakter, 20 per halaman, tanpa balasan/edit), Delete comment oleh pemilik komentar. Guest yang menekan Like/Comment diarahkan ke Login.

**Selesai kalau:** tidak bisa Like dua kali, komentar kosong/501 karakter ditolak, HTML di komentar tampil sebagai teks (tidak dieksekusi), orang lain tidak bisa menghapus komentar kita.

### Blok 8 — Edit karya (Hari 10)
**Baca:** `docs/sequence-edit.md`.

**Kerjakan:** Edit judul, deskripsi, sampul (komik), dan susunan/penggantian gambar. Hanya pemilik; Admin boleh untuk semua karya.

**Selesai kalau:** Reader biasa/uploader lain mendapat 403, file gambar lama yang diganti ikut terhapus dari disk.

### Blok 9 — Delete karya, Report, Admin (Hari 11)
**Baca:** `docs/sequence-delete.md`, `docs/sequence-report.md`.

**Kerjakan:** Delete karya dengan Confirm (hapus berantai: bab, gambar, Comment, Like, Report, dan file di disk), Report karya oleh Reader, halaman `/admin/reports` untuk Admin (Resolve laporan, Delete karya, Delete comment apa pun).

**Selesai kalau:** setelah Delete, tidak ada file yatim di `static/uploads/`, Reader tidak bisa membuka `/admin/reports` (403), laporan yang sudah di-Resolve berpindah status.

### Blok 10 — Gabung desain dan responsif (Hari 12)
**Baca:** semua isi `docs/design/`, `docs/design/README.md`.

**Kerjakan:** terapkan layar dari partner desain (mobile dulu, lalu desktop), rapikan CSS, konsistenkan teks UI sesuai aturan teks UI (Login, Upload, dst. tetap bahasa Inggris; pesan status Failed!/Success!). Layar yang belum didesain partner: pakai gaya yang sama, jangan mengarang gaya baru.

**Selesai kalau:** semua halaman nyaman di layar HP dan laptop, tidak ada teks UI yang melanggar aturan bahasa.

### Blok 11 — Tes menyeluruh dan keamanan (Hari 13)
**Baca:** `docs/business-rules.md`.

**Kerjakan:** jalankan semua alur dari `docs/use-case.md` sebagai Guest, Reader, Uploader, Admin. Cek: CSRF di semua form POST, akses halaman milik orang lain, file upload berbahaya (file `.php` diganti nama jadi `.jpg`), XSS di judul/deskripsi/komentar, SQL injection di Search, `SECRET_KEY` tidak di-hardcode. Perbaiki semua bug yang ketemu.

**Selesai kalau:** daftar tes manual (tulis di `docs/test-checklist.md`) semua tercentang.

### Blok 12 — Cadangan waktu (Hari 14)
- Selesaikan sisa dari blok yang molor.
- `README.md` (deskripsi, cara menjalankan, cara membuat akun Admin).
- Seed data contoh untuk demo (jangan pakai NIM asli).
- Putuskan cara demo/deploy (laptop sendiri atau hosting gratis).

---

## Setelah MVP selesai (dikerjakan setelah Blok 12)
- **Comment per bab** (keputusan pemilik): selain Comment di halaman karya, ada kolom Comment di halaman tiap bab komik.
  - Rencana data: tambah kolom `chapter_id` (boleh kosong) di tabel `comments`. Kosong = Comment untuk karya, terisi = Comment untuk bab.
  - Dokumen sudah disamakan. Kolom ditambahkan otomatis ke database lama saat aplikasi dijalankan (`ALTER TABLE` sekali jalan).
- **Tampilan baru dari referensi desktop** (keputusan pemilik, gambar di `docs/design/`): navbar desktop (logo, kotak Search, ikon Login/Sign Up, bulatan profil), navbar HP (logo, profil, Log Out berikon), kotak panel di beranda, semua link berbentuk tombol dengan animasi hover.
- **Halaman Profile** (keputusan pemilik): ikon, username, email kampus, Log Out. Tanpa Pengaturan.
- **Notifikasi, Bookmark, History, Setting, daftar user Admin** (keputusan pemilik): lonceng dengan angka merah (99+) untuk Like/Comment di karya sendiri; Bookmark karya/bab; History bab yang dibaca; halaman Setting (gear) berisi History, Bookmark, Log Out; menu "Users" untuk Admin dengan waktu Sign Up dan terakhir aktif. Tabel baru `notifications`, `bookmarks`, `reading_history`, kolom `users.last_active_at`.
- **Username baru + Novel** (keputusan pemilik): username 3-300 karakter huruf/angka/spasi dan bisa diubah di Profile (username lama dengan `_` otomatis jadi spasi). Jenis karya Novel: sampul + bab berisi teks (ketik atau `.txt`, kolom `content` di `chapters`), bagian Novel Terbaru di beranda (3 bab terbaru per kartu), halaman bab dengan bar bawah + Setting baca (`docs/design/novel_*.jpeg`, disimpan di browser). Like, Comment, Report, Edit, Delete, Search, dan Profile publik ikut berlaku.
- **Foto profil + Profile publik** (keputusan pemilik): pensil di bulatan Profile untuk pilih gambar dan crop bulat (kolom `avatar_url` di `users`). Nama pengguna di Comment, halaman karya, dan laporan Admin menuju `/users/<username>` yang menampilkan karya pengguna itu. Menu Upload juga tampil untuk Guest (diarahkan ke Login).
- **Report per bab** (keputusan pemilik): kolom `chapter_id` (boleh kosong) di tabel `reports`, tombol Report di bar bawah halaman baca bab.
- **Tata letak baca bab** (keputusan pemilik, `docs/design/layout-bab-komik-*`): header hanya judul komik dan nomor bab, bar bawah melayang (Sebelumnya, Bab, Comment, Report, Home, Selanjutnya), popup daftar bab, tombol panah ke akhir bab / ke atas. Navbar bawah HP di halaman lain juga melayang.

## Kalau waktu mepet, yang boleh dipotong (urutan dari yang pertama dipotong)
1. Penyempurnaan desktop di Blok 10 (cukup mobile).
2. Paginasi Comment (tampilkan semua dulu).
3. Penggantian gambar satu-satu di Edit (cukup edit judul/deskripsi/sampul).

**Jangan dipotong:** validasi email kampus, validasi upload, pengecekan hak akses (role), CSRF, Delete berantai. Itu inti keamanan dan kebenaran data.

---

**Terkait:** [test-checklist](test-checklist.md) · [activity-upload](activity-upload.md) · [business-rules](business-rules.md) · [class-diagram](class-diagram.md)
