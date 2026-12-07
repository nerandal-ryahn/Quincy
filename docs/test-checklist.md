# Test Checklist — Quincy (Blok 11)

> Daftar tes sebelum demo. Bagian A sudah dicek otomatis lewat skrip tes (database sementara, tidak menyentuh data asli).
> Bagian B harus dicoba sendiri di browser, karena skrip tidak bisa menekan tombol atau melihat tampilan.
> Blok 11 selesai kalau semua kotak tercentang.

Akun untuk tes manual: buat 3 akun lewat Sign Up (contoh NIM dummy `111111111111`, `222222222222`, `444444444444`) dan 1 Admin lewat `flask --app run create-admin`.

## A. Sudah dicek otomatis

### Akun (sequence-auth.md)
- [x] Sign Up hanya menerima `<NIM 12 digit>@mhs.uin-antasari.ac.id`. Ditolak: gmail, 13 digit, ada huruf, domain palsu (`...ac.id.evil.com`), tanpa `mhs.`
- [x] Email huruf besar disimpan huruf kecil; email dan username (beda huruf besar/kecil) tidak bisa dipakai dua kali
- [x] Password 8-128 karakter, disimpan sebagai hash (bukan teks asli)
- [x] Login salah memberi pesan yang sama untuk email tidak terdaftar dan password salah
- [x] Cookie sesi `HttpOnly`; Log Out hanya lewat POST dan benar-benar menghapus sesi
- [x] `?next=` setelah Login hanya boleh ke halaman Quincy sendiri. Ditolak: `https://...`, `//...`, `/\...`, tab, baris baru (**bug diperbaiki di Blok 11**)

### Hak akses (use-case.md)
- [x] Matriks 18 aksi × 5 peran (Guest, Reader, Uploader lain, pemilik, Admin): Guest diarahkan ke Login, yang tidak berhak dapat 403, data tidak berubah
- [x] Admin tidak bisa Upload dan Report; Admin bisa Like dan Comment (keputusan pemilik setelah MVP)
- [x] Hanya pemilik yang bisa Upload bab lanjutan ke komiknya; hanya pemilik dan Admin yang bisa Edit/Delete karya
- [x] Delete comment: hanya penulisnya atau Admin (pemilik karya pun tidak bisa)
- [x] Halaman laporan dan Tandai selesai hanya untuk Admin

### CSRF
- [x] Semua 14 route POST menolak request tanpa token atau dengan token palsu (400)
- [x] Semua `<form method="post">` di template membawa `csrf_token`

### Upload berbahaya (business-rules.md bagian 3)
- [x] Ditolak: file `.php` diganti nama `.jpg`, ekstensi `.php`, SVG berisi script, HTML diganti `.png`, GIF diganti `.png`, PNG terpotong, file kosong, ekstensi ganda `x.png.php`, tanpa ekstensi
- [x] Ditolak: "gambar bom" (header 30000×30000 piksel); perlindungan Pillow tidak dimatikan
- [x] Upload gagal tidak meninggalkan file dan tidak menaikkan role
- [x] Nama file dari user tidak dipakai (`../../run.png` disimpan sebagai `uploads/illustrations/<UUID>.png`)
- [x] Lebih dari 40 MB sekali kirim ditolak (413)
- [x] JPEG asli yang disisipi kode PHP di ujungnya tetap diterima sebagai gambar, tapi disajikan sebagai `image/jpeg` dan tidak pernah dijalankan (Flask tidak menjalankan PHP)

### XSS
- [x] `<script>` dan `<img onerror>` di judul, deskripsi, judul bab, Comment, alasan Report, dan kata kunci Search tampil sebagai teks di semua halaman (beranda, Search, detail, baca bab, Edit, Report, Laporan Admin)
- [x] Judul berisi tanda kutip tidak bisa keluar dari atribut dialog Delete

### SQL injection
- [x] Kata kunci `' OR '1'='1`, `%`, `_`, `'; DROP TABLE works; --`, `UNION SELECT` di Search: hasil 0, tidak error, tabel utuh

### Rahasia dan git
- [x] Aplikasi menolak jalan tanpa `SECRET_KEY` di `.env`; nilai kuncinya tidak ada di kode
- [x] `.env`, `instance/` (database), dan `app/static/uploads/` tidak ter-commit, juga tidak di riwayat git

### Alur per fitur (skrip Blok 3-10, dijalankan ulang di Blok 11)
- [x] Upload komik (dengan sampul), bab lanjutan, ilustrasi: validasi, urutan gambar, gagal simpan bersih, role jadi Uploader
- [x] Beranda, baca komik, lihat ilustrasi, 404 rapi
- [x] Search: judul, filter jenis, paginasi
- [x] Like/Unlike, Comment 1-500 karakter, paginasi Comment, Delete comment
- [x] Edit karya dan Edit bab (susun ulang, tambah, hapus gambar)
- [x] Delete karya berantai (bab, gambar, Comment, Like, laporan, file), Report, Tandai selesai
- [x] Bar menu sesuai peran

## B. Tes manual di browser (dicentang pemilik)

Jalankan `flask --app run run --debug`, buka `http://127.0.0.1:5000`. Coba di mode HP (F12 → Ctrl+Shift+M, pilih iPhone SE) dan di layar laptop.

### Guest
- [X] Beranda tampil tanpa Login; bar menu hanya Home dan Search
- [X] Buka komik, baca bab, pindah bab dengan ‹ ›; buka ilustrasi
- [X] Search judul + filter Komik/Ilustrasi + pindah halaman
- [X] Tombol Like/Comment diganti ajakan Login; setelah Login kembali ke halaman karya tadi

### Reader
- [X] Sign Up dengan email kampus, lalu Login
- [X] Upload komik baru: pilih sampul + beberapa gambar, susun urutan dengan ▲▼, hapus satu dengan ✕, Upload → Success!
- [X] Matikan Wi-Fi sebentar saat Upload → Failed! + tombol Retry; nyalakan lagi lalu Retry berhasil
- [X] Upload ilustrasi
- [X] Like lalu Unlike; Comment; Delete comment sendiri (dialog Confirm muncul, Cancel membatalkan)
- [X] Report karya orang lain → Success!

### Uploader (pemilik karya)
- [X] Upload bab lanjutan dari halaman komik
- [X] Edit judul/deskripsi/sampul; Edit bab: susun ulang, tambah, hapus gambar → Save
- [X] Delete karya sendiri: dialog Confirm → beranda dengan Success!, file karya hilang dari `app/static/uploads/`
- [X] Login sebagai akun lain: tombol Edit/Delete tidak muncul di karya itu

### Admin
- [X] Bar menu berisi Laporan (bukan Upload); tidak ada tombol Like/Comment/Report
- [X] Laporan tampil terbaru dulu; Tandai selesai menghilangkannya dari daftar
- [X] Edit dan Delete karya orang lain; Delete comment orang lain

### Tampilan
- [X] Di HP: navbar atas satu baris, isi paling bawah tidak tertutup bar menu, tidak ada scroll ke samping
- [X] Di laptop: menu di navbar atas, sampul halaman detail tidak kebesaran
- [X] Pesan status memakai `Success!` / `Failed!` + penjelasan bahasa Indonesia

## Catatan untuk demo/deploy (Blok 12)
- Jangan jalankan dengan `--debug` di luar laptop sendiri: halaman error debug Flask bisa dipakai menjalankan kode di server.
- Kalau di-hosting dengan HTTPS, tambahkan `SESSION_COOKIE_SECURE = True`.
- Belum ada pembatasan percobaan Login (brute force). Butuh library tambahan (contoh: Flask-Limiter), jadi tanya pemilik dulu kalau perlu.

---

**Terkait:** [roadmap](roadmap.md) · [strix](strix.md) · [business-rules](business-rules.md) · [sequence-auth](sequence-auth.md) · [use-case](use-case.md)
