# Routes — Quincy (Increment 1 / MVP)

> Daftar halaman dan URL, diturunkan dari use case dan sequence diagram.
> `<id>` adalah UUID karya (`works.id`). Peran: **G** = Guest, **R** = Reader, **U** = Uploader, **A** = Admin.
> Kolom **Akses** menyebut siapa yang boleh. "pemilik" = pemilik karya atau penulis Comment yang bersangkutan.

## Halaman publik (Guest sampai Admin)

| Method | URL | Halaman | Akses | Diagram |
|---|---|---|---|---|
| GET | `/` | Beranda (Komik Baru, Bab Baru, Ilustrasi Terbaru, Novel Terbaru) | G R U A | `sequence-read.md` |
| GET | `/search` | Search dan katalog. Parameter: `q` (kata kunci), `type` (`all`, `comic`, `novel`, `illustration`), `page` | G R U A | `sequence-search.md` |
| GET | `/comics/<id>` | Detail komik (sampul, daftar bab, jumlah Like, Comment) | G R U A | `sequence-read.md` |
| GET | `/comics/<id>/chapters/<chapter_number>` | Baca bab komik + Comment bab itu | G R U A | `sequence-read.md`, `sequence-comment.md` |
| GET | `/novels/<id>` | Detail novel (sampul, daftar bab, jumlah Like, Comment) | G R U A | `business-rules.md` bagian 12 |
| GET | `/novels/<id>/chapters/<chapter_number>` | Baca bab novel + Setting baca + Comment bab itu | G R U A | `business-rules.md` bagian 12 |
| GET | `/illustrations/<id>` | Halaman ilustrasi (gambar, jumlah Like, Comment) | G R U A | `sequence-read.md` |

URL bab komik dan novel memakai satu route yang sama (`read.read_chapter`); awalan `comics` atau `novels` harus cocok dengan jenis karyanya, kalau tidak 404.

## Akun

| Method | URL | Halaman | Akses | Diagram |
|---|---|---|---|---|
| GET, POST | `/signup` | Formulir Sign Up | G | `sequence-auth.md` |
| GET, POST | `/login` | Formulir Login (parameter `next` untuk tujuan setelah login) | G | `sequence-auth.md` |
| POST | `/logout` | Log Out (dengan dialog konfirmasi di antarmuka) | R U A | `sequence-auth.md` |
| GET | `/profile` | Profile sendiri: foto profil + pensil, username, email kampus, Ubah username, Log Out | R U A | `business-rules.md` bagian 11 |
| POST | `/profile/username` | Ubah username (field `username`) | R U A | `business-rules.md` bagian 1 dan 11 |
| POST | `/profile/avatar` | Ganti foto profil (field `avatar`, hasil crop dari browser) | R U A | `business-rules.md` bagian 11 |
| GET | `/users/<username>` | Profile publik: foto, username, komik, novel, dan ilustrasi miliknya. Milik sendiri diarahkan ke `/profile` | G R U A | `business-rules.md` bagian 11 |

## Notifikasi, Setting, History, Bookmark (setelah MVP)

| Method | URL | Halaman | Akses | Diagram |
|---|---|---|---|---|
| GET | `/notifications` | Daftar notifikasi (20 per halaman). `?panel=1` = potongan HTML untuk panel lonceng. Membuka = semua ditandai dibaca | R U A | `business-rules.md` bagian 13 |
| GET | `/settings` | Menu History, Bookmark, Log Out (Guest: Login) | G R U A | `business-rules.md` bagian 14 |
| GET | `/history` | Bab yang pernah dibaca, terbaru dulu | R U A | `business-rules.md` bagian 14 |
| GET | `/bookmarks` | Daftar Bookmark (sampul + detail) | R U A | `business-rules.md` bagian 14 |
| POST | `/works/<id>/bookmark` | Bookmark/batal Bookmark seluruh karya | R U A (Guest ke Login) | `business-rules.md` bagian 14 |
| POST | `/comics/<id>/chapters/<n>/bookmark`, `/novels/<id>/chapters/<n>/bookmark` | Bookmark/batal Bookmark satu bab | R U A (Guest ke Login) | `business-rules.md` bagian 14 |
| POST | `/bookmarks/<bookmark_id>/delete` | Hapus satu Bookmark dari daftar | pemilik Bookmark | `business-rules.md` bagian 14 |

## Upload

| Method | URL | Halaman | Akses | Diagram |
|---|---|---|---|---|
| GET | `/upload` | Pilih jenis Upload (komik baru, novel baru, ilustrasi, bab komik/novel lanjutan) | R U | `activity-upload.md` |
| GET, POST | `/upload/comic` | Formulir komik baru (info, sampul, bab pertama, 1-20 gambar) | R U | `sequence-upload.md` |
| GET, POST | `/upload/chapter` | Formulir bab komik lanjutan (pilih komik milik sendiri). Parameter opsional: `comic` untuk memilih komik | U | `sequence-upload.md` |
| GET, POST | `/upload/novel` | Formulir novel baru (info, sampul, bab pertama: ketik teks atau file `.txt`) | R U | `business-rules.md` bagian 3 |
| GET, POST | `/upload/novel-chapter` | Formulir bab novel lanjutan (pilih novel milik sendiri). Parameter opsional: `novel` | U | `business-rules.md` bagian 3 |
| GET, POST | `/upload/illustration` | Formulir ilustrasi (info, 1 gambar) | R U | `sequence-upload.md` |

Guest yang membuka URL Upload diarahkan ke `/login?next=...`.

## Interaksi pada karya

| Method | URL | Aksi | Akses | Diagram |
|---|---|---|---|---|
| POST | `/works/<id>/like` | Like atau Unlike (toggle) | R U | `sequence-like.md` |
| POST | `/works/<id>/comments` | Tambah Comment untuk karya | R U | `sequence-comment.md` |
| POST | `/comics/<id>/chapters/<chapter_number>/comments`, `/novels/<id>/chapters/<chapter_number>/comments` | Tambah Comment untuk satu bab komik/novel | R U | `sequence-comment.md` |
| POST | `/comments/<comment_id>/reply` | Balas Comment (balasan satu tingkat, masuk ke komen utamanya) | R U A (Guest ke Login) | `business-rules.md` bagian 5 |
| POST | `/comments/<comment_id>/delete` | Delete comment (komen utama berbalasan jadi "sudah dihapus") | penulis Comment, A | `sequence-comment.md` |
| GET, POST | `/works/<id>/report` | Formulir dan kirim Report untuk karya | R U | `sequence-report.md` |
| GET, POST | `/comics/<id>/chapters/<chapter_number>/report`, `/novels/<id>/chapters/<chapter_number>/report` | Formulir dan kirim Report untuk satu bab komik/novel | R U | `sequence-report.md` |

## Kelola karya

| Method | URL | Aksi | Akses | Diagram |
|---|---|---|---|---|
| GET, POST | `/works/<id>/edit` | Formulir dan simpan Edit karya (judul, deskripsi, sampul atau gambar ilustrasi) + daftar bab untuk diedit | pemilik karya (U), A | `sequence-edit.md` |
| GET, POST | `/works/<id>/chapters/<n>/edit` | Edit satu bab komik: judul bab, ganti/susun ulang/tambah/hapus gambar (1-20). Bab novel: judul dan isi (ketik atau `.txt`). Keputusan pemilik: Edit komik dibagi 2 halaman | pemilik karya (U), A | `sequence-edit.md` |
| POST | `/works/<id>/delete` | Delete karya (dengan dialog konfirmasi di antarmuka) | pemilik karya (U), A | `sequence-delete.md` |

## Admin

| Method | URL | Aksi | Akses | Diagram |
|---|---|---|---|---|
| GET | `/admin/reports` | Daftar laporan `OPEN`, terbaru dulu | A | `sequence-report.md` |
| GET | `/admin/users` | Daftar semua akun: username, email, role, Sign Up, terakhir aktif (50 per halaman) | A | `business-rules.md` bagian 15 |
| POST | `/admin/reports/<report_id>/resolve` | Tandai laporan selesai (`RESOLVED`) | A | `sequence-report.md` |

Admin yang Delete karya dari laporan memakai `/works/<id>/delete`.

## File statis
- `/static/uploads/...` untuk gambar (sampul, bab, ilustrasi, foto profil di `uploads/avatars/`).
- `/static/css/`, `/static/js/` untuk tampilan.

## Aturan umum
- Karya, bab, atau Comment yang tidak ditemukan: halaman **404**.
- Pengguna login tapi tidak berhak (misalnya bukan pemilik): halaman **403** dengan pesan `Failed!` dan penjelasan.
- Guest membuka halaman atau aksi yang butuh login: diarahkan ke `/login?next=<URL asal>`.
- Aksi yang mengubah data (Upload, Edit, Delete, Like, Comment, Report, Log Out) memakai **POST**, bukan GET.
- Tidak ada URL pengaturan (`/settings`), Fav, atau Login dengan Google (di luar MVP).
- Guest yang membuka `/profile` diarahkan ke `/login?next=/profile`.

---

**Terkait:** [use-case](use-case.md) · [database](database.md) · [sequence-auth](sequence-auth.md) · [sequence-comment](sequence-comment.md) · [sequence-delete](sequence-delete.md) · [sequence-edit](sequence-edit.md) · [sequence-like](sequence-like.md) · [sequence-read](sequence-read.md) · [sequence-report](sequence-report.md) · [sequence-search](sequence-search.md) · [sequence-upload](sequence-upload.md) · [activity-upload](activity-upload.md) · [business-rules](business-rules.md)
