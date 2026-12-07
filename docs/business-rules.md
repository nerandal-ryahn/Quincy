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
| Username: 3-300 karakter, hanya huruf A-Z/a-z, angka, dan spasi (titik, koma, pagar, garis bawah, dan simbol lain ditolak). Spasi di awal/akhir dibuang, spasi ganda jadi satu. Unik, tidak membedakan huruf besar dan kecil (karena dipakai di link Profile). | Pemilik (format, 300), Tim (minimal 3, rapikan spasi) |
| Username diisi sendiri saat Sign Up dan bisa diubah kapan saja di halaman Profile (aturan format sama). | Pemilik |
| Username lama yang berisi garis bawah otomatis diganti spasi saat aplikasi dijalankan (`nara_demo` jadi `nara demo`). Kalau hasilnya bentrok dengan username lain atau kurang dari 3 karakter, username lama dibiarkan sampai pemiliknya mengubah sendiri. | Pemilik (ganti spasi), Tim (kalau bentrok) |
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
- **Admin**: baca, Search, Like, Comment, Edit dan Delete semua karya, Delete semua comment, tangani laporan. Admin tidak Upload dan tidak Report (Admin yang menangani laporan). Like dan Comment untuk Admin ditambahkan atas keputusan pemilik setelah MVP.

## 3. Upload karya

| Aturan | Nilai | Sumber |
|---|---|---|
| Jenis karya | Komik (bab berisi gambar), Novel (bab berisi teks), dan Ilustrasi | Pemilik |
| Format gambar (sampul, gambar bab, ilustrasi) | PNG, JPG, JPEG saja. Format lain (GIF, WEBP, SVG, PDF, ZIP) ditolak. | Pemilik |
| Jumlah gambar per bab | 1-20 | Pemilik |
| Jumlah gambar ilustrasi | tepat 1 | Pemilik |
| Sampul komik dan novel | 1 gambar, dikirim uploader terpisah dari isi bab, wajib saat membuat komik/novel baru, tidak diminta untuk bab lanjutan | Pemilik (terpisah, novel wajib sampul), Tim (komik wajib) |
| Isi bab novel | Diketik/ditempel di kotak teks ATAU dari file `.txt` (UTF-8, maks 1 MB), tidak boleh keduanya sekaligus. Teks biasa tanpa format, 1-100.000 karakter. Setiap baris jadi satu paragraf, baris kosong dilewati. File `.txt` hanya dibaca, tidak disimpan. | Pemilik (ketik atau .txt), Tim (angka batas) |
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
| Edit mencakup judul, deskripsi, sampul (komik dan novel), judul bab, serta mengganti, menyusun ulang, menambah, dan menghapus gambar dalam batas 1-20 per bab atau tepat 1 (ilustrasi). Bab novel: judul dan isi (ketik ulang atau file `.txt`). Edit tidak mengubah waktu publikasi dan pemilik. | Tim |
| Delete karya selalu meminta konfirmasi dan menghapus semua bab, gambar, sampul, Comment, Like, dan laporan terkait, termasuk file-nya. Tidak bisa dibatalkan. | Tim |
| Menghapus satu bab saja belum ada. | Tim |

## 5. Comment

| Aturan | Sumber |
|---|---|
| Comment masuk MVP. Reader, Uploader, dan Admin bisa Comment di semua karya dan bab. Guest tidak. | Pemilik (Admin ditambahkan setelah MVP) |
| Comment bisa untuk karya (di halaman komik, novel, atau ilustrasi) atau untuk satu bab komik/novel (di halaman baca bab). Keduanya terpisah: Comment bab hanya tampil di bab itu, tidak di halaman karya. | Pemilik (Comment per bab) |
| Isi: teks biasa, 1-500 karakter, tanpa edit. | Tim (500 karakter mengikuti desain referensi) |
| Tampilan: foto profil bulat di kiri atas, di kanannya username (tanpa @) dan waktu, lalu isi Comment. | Pemilik |
| Balasan (tombol "Balas", semua user login): satu tingkat. Membalas sebuah balasan tetap masuk ke daftar balasan komen utama yang sama. Balasan tampil di bawah komen utamanya, terlama di atas. Isi 1-500 karakter. | Pemilik (balasan), Tim (satu tingkat dipilih pemilik dari opsi) |
| Daftar Comment (karya maupun bab): komen utama terbaru dulu, 20 per halaman (balasan ikut komen utamanya, tidak dihitung terpisah). | Tim |
| Delete comment: penulis untuk Comment sendiri, Admin untuk semua Comment. Komen utama yang punya balasan diganti tulisan "Comment ini sudah dihapus" dan balasannya tetap tampil; tulisan itu ikut hilang setelah balasan terakhirnya dihapus. | Tim (hak hapus), Pemilik (balasan tetap) |

## 6. Like

| Aturan | Sumber |
|---|---|
| Like masuk MVP. Reader, Uploader, dan Admin bisa Like semua karya. Guest tidak. | Pemilik (Admin ditambahkan setelah MVP) |
| Like untuk karya saja. Satu pengguna satu Like per karya, tekan lagi untuk Unlike. | Tim |
| Jumlah Like tampil di halaman karya (juga untuk Guest). | Tim |

## 7. Search

| Aturan | Sumber |
|---|---|
| Search masuk MVP. Semua peran bisa Search. | Pemilik |
| Cari berdasarkan judul karya saja, tidak membedakan huruf besar dan kecil, cocok jika judul memuat kata kunci. | Tim |
| Kata kunci maksimal 100 karakter. Kata kunci kosong menampilkan katalog semua karya. | Tim |
| Filter jenis: Semua, Komik, Novel, Ilustrasi. | Tim (mengikuti desain referensi) |
| Urutan: terbaru dulu. Ukuran halaman: 12 item. | Tim |

## 8. Beranda

| Aturan | Sumber |
|---|---|
| Empat bagian: Komik Baru, Bab Baru, Ilustrasi Terbaru, lalu Novel Terbaru paling bawah sebelum footer, masing-masing terbaru dulu. | Pemilik (dari diagram partner; Novel Terbaru keputusan pemilik) |
| "Bab Baru" khusus bab komik. Bab novel tampil di bawah kartu Novel Terbaru: 3 bab terbaru per novel (nomor dan judul bab), yang terbaru di atas, masing-masing bisa diklik. | Pemilik |
| Jumlah item per bagian: 6. "Lihat semua" pada Komik, Ilustrasi, dan Novel membuka Search dengan filter jenis yang sesuai. | Tim |
| Kartu komik dan novel menampilkan sampul, kartu ilustrasi menampilkan preview gambarnya. | Pemilik |

## 9. Report

| Aturan | Sumber |
|---|---|
| Report diteruskan ke Admin. Semua pengguna yang login bisa Report (Reader dan Uploader). | Pemilik |
| Report untuk karya (dari halaman karya) atau untuk satu bab komik/novel (dari halaman baca bab). Bukan untuk Comment. Isi alasan: 1-500 karakter. | Tim (karya), Pemilik (per bab) |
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
| Isi Profile sendiri: foto profil (atau ikon orang kalau belum ada) dengan tombol pensil, username, email kampus, tombol "Ubah username", tombol Log Out. Tidak ada tombol Pengaturan. | Pemilik |
| Foto profil: klik pensil, pilih gambar dari perangkat, lalu crop di popup dengan lingkaran putus-putus putih (geser dan zoom). Foto tampil bulat di navbar dan halaman Profile. | Pemilik |
| Format foto profil PNG, JPG, JPEG, maks 2 MB (sama dengan sampul). Server menyimpannya ulang sebagai PNG 256x256 dengan nama acak; foto lama dihapus setelah foto baru tersimpan. | Tim |
| Nama pengguna di Comment, halaman karya, dan halaman laporan Admin bisa diklik menuju Profile publik pengguna itu (`/users/<username>`). Bisa dibuka semua peran, termasuk Guest. | Pemilik |
| Profile publik: foto profil, username, daftar komik, novel, dan ilustrasi miliknya. Tanpa email (berisi NIM) dan tanpa Log Out. Membuka Profile publik milik sendiri diarahkan ke `/profile`. | Pemilik (isi), Tim (tanpa email) |

## 12. Baca novel dan Setting baca

| Aturan | Sumber |
|---|---|
| Halaman bab novel memakai tata letak baca komik: header judul novel + nomor bab, bar bawah melayang (Sebelumnya, Bab, Comment, Report, Setting, Home, Selanjutnya), popup daftar bab, tombol panah ke akhir bab / ke atas. Tanpa tombol atas "Chapters list" dari desain. | Pemilik (`docs/design/novel_chapter_page.jpeg`) |
| Tombol Setting (ikon gear) membuka panel dengan Pratinjau langsung di bawahnya. Isi: Tema (Situs, Kertas, Sepia, Sage, Malam, Grafit, OLED), Warna sendiri (latar dan teks + angka kontras), Font, Ukuran, Jarak baris, Jarak paragraf, Indentasi baris pertama, Perataan (kiri/tengah/kanan), Lebar penuh, Ketebalan. Bagian "Formatting" di desain dilewati karena isinya tidak terlihat. | Pemilik (`docs/design/novel_setting*.jpeg`) |
| Font: Default (font web), Palatino Linotype, Gabriela, Noto Serif, Spectral, Noticia Text, Times New Roman, PT Serif Caption, Alegreya, Merriweather. Palatino dan Times New Roman memakai font bawaan perangkat (di HP Android diganti font serif lain); sisanya disimpan di server (lisensi SIL OFL). | Pemilik (5-10 font dari desain) |
| Setting disimpan di browser masing-masing (berlaku juga untuk Guest, untuk semua novel). Ganti browser/perangkat = kembali ke setting awal. Setting awal: Tema Situs, Default, 18 px, jarak baris 1,7, jarak paragraf 16 px, tanpa indentasi, rata kiri. | Pemilik (simpan di browser), Tim (nilai awal) |

## 13. Notifikasi

| Aturan | Sumber |
|---|---|
| Pemilik karya mendapat notifikasi setiap ada Like, Comment, atau balasan Comment di karyanya (termasuk di bab dan dari Admin). Like/Comment pemilik di karyanya sendiri tidak memunculkan notifikasi. | Pemilik (notifikasi), Tim (karya sendiri) |
| Balasan juga memberi notifikasi ke penulis komen yang dibalas ("membalas Comment-mu"). Satu orang paling banyak satu notifikasi per balasan, dan tidak ada notifikasi untuk balasan ke komen sendiri. | Pemilik |
| Isi notifikasi: foto + username pelaku, Like atau Comment, jenis dan judul karya, nomor bab (untuk Comment bab), isi Comment, waktu. Klik menuju tempat Like/Comment itu. | Pemilik |
| Lonceng di navbar: laptop di kanan kotak Search; HP di kiri tombol Login (Guest) atau foto profil (login). Angka merah = jumlah belum dibaca, lebih dari 99 ditulis "99+". | Pemilik |
| Klik lonceng membuka panel 10 notifikasi terbaru + link "Lihat semua" (halaman `/notifications`, 20 per halaman). Membuka panel atau halaman itu membuat semua notifikasi dianggap dibaca. Guest yang mengklik lonceng diarahkan ke Login. | Pemilik |
| Unlike atau Delete comment ikut menghapus notifikasinya. Delete karya ikut menghapus semua notifikasi karya itu. | Pemilik (Unlike), Tim (lainnya) |

## 14. Bookmark, History, dan Setting

| Aturan | Sumber |
|---|---|
| Bookmark untuk seluruh karya (komik, novel, ilustrasi; tombol di sebelah Like) atau untuk satu bab komik/novel (ikon di pojok kanan header halaman baca bab). Tekan sekali menyimpan, tekan lagi membatalkan. | Pemilik |
| Bookmark dan History hanya untuk user login (Reader, Uploader, Admin). Guest yang menekan Bookmark atau membuka History/Bookmark diarahkan ke Login. | Pemilik |
| Daftar Bookmark: sampul di kiri; di kanan judul karya, lalu "Bab N · judul bab" (atau "Seluruh karya"). Terbaru dulu, 20 per halaman, bisa dihapus satu per satu. | Pemilik (tampilan), Tim (urutan) |
| History: bab komik/novel yang dibuka user login, satu baris per bab (dibuka lagi = naik ke atas), terbaru dulu, 20 per halaman. Disimpan di database, jadi sama di semua perangkat. | Pemilik (History, hanya login), Tim (satu baris per bab) |
| Setting (ikon gear di navbar, di kiri lonceng; beda dengan Setting baca novel): halaman menu berisi History, Bookmark, dan Log Out (Guest: Login). Log Out tetap ada juga di navbar dan Profile. | Pemilik |

## 15. Admin: daftar user

| Aturan | Sumber |
|---|---|
| Menu "Users" khusus Admin (di sebelah Laporan) berisi semua akun: username (link ke Profile), email kampus, role, waktu Sign Up, dan terakhir aktif. Sign Up terbaru di atas, 50 per halaman. Waktu ditampilkan dalam WITA. | Pemilik (isi), Tim (urutan, WITA) |
| "Terakhir aktif" = terakhir membuka halaman web saat login, dicatat paling sering 5 menit sekali supaya database tidak ditulis di setiap klik. Akun yang belum pernah aktif sejak fitur ini ada tertulis "Belum pernah". | Tim |

## 16. Di luar MVP (jangan dibuat)
Login dengan Google, Fav, halaman Pengaturan akun, Like pada Comment, draft karya, hapus satu bab, verifikasi email lewat link, Report untuk Comment.

---

**Terkait:** [use-case](use-case.md) · [sequence-auth](sequence-auth.md) · [sequence-delete](sequence-delete.md) · [sequence-report](sequence-report.md) · [sequence-upload](sequence-upload.md)
