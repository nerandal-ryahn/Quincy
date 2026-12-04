# Business Rules — Quincy (Increment 1 / MVP)

> Aturan bisnis dan angka batas. Dokumen ini punya prioritas **tertinggi setelah instruksi pemilik**.
> Kolom **Sumber**: `Pemilik` = diputuskan pemilik proyek. `Tim` = diputuskan saat pengerjaan karena pemilik menyerahkannya atau belum menentukan, **boleh diubah**.

## 1. Akun dan email kampus

| Aturan | Sumber |
|---|---|
| Hanya email berformat `<NIM 12 digit>@mhs.uin-antasari.ac.id` yang bisa Sign Up dan Login (menjadi Reader atau Uploader). Contoh dummy: `123456789012@mhs.uin-antasari.ac.id`. | Pemilik |
| Email dengan format lain tidak bisa membuat akun dan hanya bisa memakai web sebagai Guest (membaca dan Search). | Pemilik |
| Pola validasi email: `^[0-9]{12}@mhs\.uin-antasari\.ac\.id$`, tidak membedakan huruf besar dan kecil, disimpan dalam huruf kecil. Pola ditaruh di satu tempat (konfigurasi) supaya mudah diubah. | Tim (angka 12 digit mengikuti contoh pemilik) |
| Verifikasi hanya berupa cek format. Tidak ada email konfirmasi di MVP. | Pemilik (cek format), Tim (tanpa email konfirmasi) |
| Username: 3-30 karakter, hanya huruf, angka, dan garis bawah, unik (tidak membedakan huruf besar dan kecil). | Tim |
| Password: minimal 8 karakter, maksimal 128. Disimpan sebagai hash. | Tim |
| Akun baru berperan Reader. Reader menjadi Uploader saat Upload pertamanya berhasil. | Pemilik |
| Akun Admin dibuat manual oleh pemilik proyek (perintah atau skrip khusus), bukan lewat Sign Up. | Tim |
| Sesi login memakai cookie sesi Flask. Tidak ada fitur "ingat saya". | Tim |

Catatan: cek format tidak membuktikan email itu milik pendaftar. Kalau nanti perlu, tambahkan verifikasi lewat link konfirmasi.

## 2. Peran dan hak akses

Lihat tabel lengkap di `use-case.md`. Ringkasnya:
- **Guest**: baca, lihat karya, Search. Menu Upload tetap tampil untuk Guest (sama dengan user login); membukanya mengarahkan ke Login (keputusan pemilik).
- **Reader**: Guest + Upload karya baru, Like, Comment, Report, Delete comment sendiri.
- **Uploader**: Reader + Upload bab lanjutan, Edit dan Delete karya sendiri.
- **Admin**: baca, Search, Edit dan Delete semua karya, Delete semua comment, tangani laporan. Admin tidak Upload, Like, atau Comment.

## 3. Upload karya

| Aturan | Nilai | Sumber |
|---|---|---|
| Jenis karya | Komik (punya bab) dan Ilustrasi | Pemilik |
| Format gambar (sampul, gambar bab, ilustrasi) | PNG, JPG, JPEG saja. Format lain (GIF, WEBP, SVG, PDF, ZIP) ditolak. | Pemilik |
| Jumlah gambar per bab | 1-20 | Pemilik |
| Jumlah gambar ilustrasi | tepat 1 | Pemilik |
| Sampul komik | 1 gambar, dikirim uploader terpisah dari gambar bab, wajib saat membuat komik baru, tidak diminta untuk bab lanjutan | Pemilik (terpisah), Tim (wajib) |
| Thumbnail ilustrasi | preview gambar ilustrasinya sendiri, tidak ada upload terpisah | Pemilik |
| Urutan gambar bab | diatur uploader | Pemilik |
| **Ukuran maksimal gambar bab** | **5 MB per gambar** | Tim |
| **Ukuran maksimal sampul** | **2 MB** | Tim |
| **Ukuran maksimal gambar ilustrasi** | **10 MB** | Tim |
| **Total ukuran sekali Upload** | **40 MB** (batas permintaan Flask `MAX_CONTENT_LENGTH`) | Tim |
| Judul karya | 1-100 karakter | Tim |
| Deskripsi karya | 0-1000 karakter (boleh kosong) | Tim |
| Judul bab | 1-100 karakter | Tim |
| Nomor bab | otomatis (nomor bab terakhir + 1), tidak diketik uploader | Tim |
| Dimensi gambar (lebar dan tinggi) | tidak dibatasi di MVP | Tim |
| Publikasi | langsung terbit, tidak ada draft | Tim |

Validasi file (berurutan): ekstensi, ukuran, lalu isi file benar-benar gambar PNG atau JPEG (bukan hanya namanya). Nama file asli diganti nama acak (UUID) dengan ekstensi aslinya. Perlindungan terhadap gambar raksasa (decompression bomb) dari library gambar jangan dimatikan.

### Dasar angka ukuran
Angka di atas dipilih berdasarkan praktik web komik lain, lalu dikecilkan karena Quincy menyimpan file di disk server kampus:

| Platform | Batas yang dipublikasikan |
|---|---|
| MangaDex | maks 20 MB per file, maks 150 MB per sesi upload |
| WEBTOON Canvas | maks 2 MB per gambar, maks 20 MB dan 100 gambar per episode |
| Tapas | maks 10 MB per halaman komik, thumbnail dan sampul di bawah 2 MB |

Referensi: `api.mangadex.org/docs/04-chapter/upload`, `webtoons-static.pstatic.net/creator101/en/pdf/Creators-Resource-Handbook-Updated.pdf`, `creators.tapas.io/creating-a-comic-episode`.

Jika uploader sering ditolak karena 5 MB per gambar terlalu kecil, naikkan angkanya (ubah di satu konstanta konfigurasi).

## 4. Edit dan Delete karya

| Aturan | Sumber |
|---|---|
| Edit: pemilik karya (Uploader) untuk karyanya sendiri dan Admin untuk semua karya. | Pemilik |
| Delete karya: pemilik karya untuk karyanya sendiri dan Admin untuk semua karya. | Pemilik (Admin), Tim (pemilik boleh Delete karyanya) |
| Edit mencakup judul, deskripsi, sampul (komik), judul bab, serta mengganti, menyusun ulang, menambah, dan menghapus gambar dalam batas 1-20 per bab atau tepat 1 (ilustrasi). Edit tidak mengubah waktu publikasi dan pemilik. | Tim |
| Delete karya selalu meminta konfirmasi dan menghapus semua bab, gambar, sampul, Comment, Like, dan laporan terkait, termasuk file-nya. Tidak bisa dibatalkan. | Tim |
| Menghapus satu bab saja belum ada. | Tim |

## 5. Comment

| Aturan | Sumber |
|---|---|
| Comment masuk MVP. Hanya Reader dan Uploader yang bisa Comment. | Pemilik |
| Comment bisa untuk karya (di halaman komik atau ilustrasi) atau untuk satu bab komik (di halaman baca bab). Keduanya terpisah: Comment bab hanya tampil di bab itu, tidak di halaman komik. | Pemilik (Comment per bab) |
| Isi: teks biasa, 1-500 karakter, tanpa balasan, tanpa edit. | Tim (500 karakter mengikuti desain referensi) |
| Daftar Comment (karya maupun bab): terbaru dulu, 20 per halaman. | Tim |
| Delete comment: penulis untuk Comment sendiri, Admin untuk semua Comment. | Tim |

## 6. Like

| Aturan | Sumber |
|---|---|
| Like masuk MVP. Hanya Reader dan Uploader yang bisa Like. | Pemilik |
| Like untuk karya saja. Satu pengguna satu Like per karya, tekan lagi untuk Unlike. | Tim |
| Jumlah Like tampil di halaman karya (juga untuk Guest). | Tim |

## 7. Search

| Aturan | Sumber |
|---|---|
| Search masuk MVP. Semua peran bisa Search. | Pemilik |
| Cari berdasarkan judul karya saja, tidak membedakan huruf besar dan kecil, cocok jika judul memuat kata kunci. | Tim |
| Kata kunci maksimal 100 karakter. Kata kunci kosong menampilkan katalog semua karya. | Tim |
| Filter jenis: Semua, Komik, Ilustrasi. | Tim (mengikuti desain referensi) |
| Urutan: terbaru dulu. Ukuran halaman: 12 item. | Tim |

## 8. Beranda

| Aturan | Sumber |
|---|---|
| Tiga bagian: Komik Baru, Bab Baru, Ilustrasi Terbaru, masing-masing terbaru dulu. | Pemilik (dari diagram partner) |
| Jumlah item per bagian: 6. "Lihat semua" pada Komik dan Ilustrasi membuka Search dengan filter jenis yang sesuai. | Tim |
| Kartu komik menampilkan sampul, kartu ilustrasi menampilkan preview gambarnya. | Pemilik |

## 9. Report

| Aturan | Sumber |
|---|---|
| Report diteruskan ke Admin. Semua pengguna yang login bisa Report (Reader dan Uploader). | Pemilik |
| Report untuk karya (dari halaman karya) atau untuk satu bab komik (dari halaman baca bab). Bukan untuk Comment. Isi alasan: 1-500 karakter. | Tim (karya), Pemilik (per bab) |
| Satu pengguna boleh melaporkan karya yang sama lebih dari sekali. | Tim |
| Status laporan: `OPEN` lalu `RESOLVED`. Admin bisa Delete karya atau menandai laporan selesai. Halaman laporan menampilkan yang `OPEN`, terbaru dulu. | Tim |

## 10. Teks antarmuka

Aturan teks yang tampil ke pengguna:
- Istilah umum tetap bahasa Inggris: `Login`, `Sign Up`, `Log Out`, `Upload`, `Edit`, `Delete`, `Report`, `Retry`, `Search`, `Like`, `Comment`, `Save`, `Cancel`, `Confirm`.
- Pesan status: judul `Failed!` atau `Success!`, lalu penjelasan bahasa Indonesia di bawahnya.
- Aksi ringan (Like, Comment) tidak memakai banner `Success!`, hanya `Failed!` bila gagal.
- Kesalahan validasi isian dan teks lain berbahasa Indonesia.

## 11. Profile

| Aturan | Sumber |
|---|---|
| Pengguna yang login (Reader, Uploader, Admin) punya halaman Profile, dibuka dari bulatan profil di navbar. | Pemilik |
| Isi Profile sendiri: foto profil (atau ikon orang kalau belum ada) dengan tombol pensil, username, email kampus, tombol Log Out. Tidak ada tombol Pengaturan. | Pemilik |
| Foto profil: klik pensil, pilih gambar dari perangkat, lalu crop di popup dengan lingkaran putus-putus putih (geser dan zoom). Foto tampil bulat di navbar dan halaman Profile. | Pemilik |
| Format foto profil PNG, JPG, JPEG, maks 2 MB (sama dengan sampul). Server menyimpannya ulang sebagai PNG 256x256 dengan nama acak; foto lama dihapus setelah foto baru tersimpan. | Tim |
| Nama pengguna di Comment, halaman karya, dan halaman laporan Admin bisa diklik menuju Profile publik pengguna itu (`/users/<username>`). Bisa dibuka semua peran, termasuk Guest. | Pemilik |
| Profile publik: foto profil, username, daftar komik dan ilustrasi miliknya. Tanpa email (berisi NIM) dan tanpa Log Out. Membuka Profile publik milik sendiri diarahkan ke `/profile`. | Pemilik (isi), Tim (tanpa email) |

## 12. Di luar MVP (jangan dibuat)
Login dengan Google, Fav, halaman Pengaturan, balasan Comment, Like pada Comment, notifikasi, draft karya, hapus satu bab, verifikasi email lewat link, Report untuk Comment.

---

**Terkait:** [use-case](use-case.md) · [sequence-auth](sequence-auth.md) · [sequence-delete](sequence-delete.md) · [sequence-report](sequence-report.md) · [sequence-upload](sequence-upload.md)
