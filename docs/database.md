# Database — Quincy (Increment 1 / MVP)

> Skema tabel, diturunkan dari `class-diagram.md` dan `business-rules.md`.
> Nama tabel dan kolom memakai bahasa Inggris, `snake_case`.

## Keputusan teknis

| Keputusan | Pilihan | Alasan |
|---|---|---|
| Database | SQLite, file di `instance/quincy.db` (jangan di-commit) | Sudah diputuskan pemilik, tanpa server tambahan |
| Akses data | **Flask-SQLAlchemy (ORM)**, bukan SQL mentah | Relasi (bab, gambar, Comment, Like), hapus berantai, dan pewarisan `Work` lebih rapi dan aman dari SQL injection. Cocok untuk pemula setelah dasar-dasarnya dipahami. |
| Pewarisan `Work` | **Single-table inheritance**: satu tabel `works` dengan kolom `type` (`comic` atau `illustration`) | Paling sederhana. Kolom `cover_url` hanya terisi untuk komik. |
| Migrasi skema | **Tidak pakai Flask-Migrate di MVP**. Tabel dibuat dengan `db.create_all()`. Kalau skema berubah saat pengembangan, hapus `instance/quincy.db` dan buat ulang. | Mengurangi hal baru yang harus dipelajari dalam 2 minggu. Konsekuensi: data uji hilang saat skema berubah. |
| ID | UUID versi 4, disimpan sebagai teks 36 karakter | Mengikuti class diagram, SQLite tidak punya tipe UUID |
| Waktu | Disimpan dalam UTC | Menghindari kebingungan zona waktu |
| Hapus berantai | Relasi memakai `cascade="all, delete-orphan"` dan foreign key SQLite dinyalakan (`PRAGMA foreign_keys=ON`) | Delete karya harus menghapus bab, gambar, Comment, Like, dan laporan terkait |

## Diagram relasi

```mermaid
erDiagram
    users ||--o{ works : uploads
    works ||--o{ chapters : has
    chapters ||--o{ comic_images : contains
    works ||--o| illustration_images : has
    users ||--o{ comments : writes
    works ||--o{ comments : has
    chapters ||--o{ comments : has
    users ||--o{ likes : gives
    works ||--o{ likes : receives
    users ||--o{ reports : submits
    works ||--o{ reports : receives
    chapters ||--o{ reports : receives
    users ||--o{ notifications : receives
    works ||--o{ notifications : about
    likes ||--o| notifications : creates
    comments ||--o| notifications : creates
    users ||--o{ bookmarks : saves
    works ||--o{ bookmarks : saved
    chapters ||--o{ bookmarks : saved
    users ||--o{ reading_history : reads
    chapters ||--o{ reading_history : read

    users {
        string id PK
        string username UK
        string campus_email UK
        string password_hash
        string role
        datetime created_at
        string avatar_url
    }
    works {
        string id PK
        string type
        string owner_id FK
        string title
        string description
        string cover_url
        datetime published_at
    }
    chapters {
        string id PK
        string comic_id FK
        int chapter_number
        string title
        datetime published_at
    }
    comic_images {
        string id PK
        string chapter_id FK
        string file_url
        int position
    }
    illustration_images {
        string id PK
        string illustration_id FK
        string file_url
    }
    comments {
        string id PK
        string work_id FK
        string chapter_id FK
        string user_id FK
        string content
        datetime created_at
    }
    likes {
        string id PK
        string work_id FK
        string user_id FK
        datetime created_at
    }
    reports {
        string id PK
        string work_id FK
        string chapter_id FK
        string reporter_id FK
        string reason
        string status
        datetime created_at
    }
```

## Tabel

### `users`
| Kolom | Tipe | Aturan |
|---|---|---|
| `id` | teks (UUID) | primary key |
| `username` | teks | unik (tanpa membedakan huruf besar dan kecil), 3-300 karakter: huruf, angka, spasi |
| `campus_email` | teks | unik, huruf kecil, harus cocok pola email kampus mahasiswa |
| `password_hash` | teks | hash, tidak pernah password polos |
| `role` | teks | `READER`, `UPLOADER`, atau `ADMIN`, default `READER` |
| `created_at` | waktu | UTC |
| `avatar_url` | teks | boleh kosong (= ikon orang). Path foto profil PNG 256x256 di `uploads/avatars/`. Ditambahkan setelah MVP (kolom dibuat otomatis oleh `add_missing_columns()`) |
| `last_active_at` | waktu | boleh kosong (= belum pernah). UTC, terakhir membuka halaman saat login, ditulis paling sering 5 menit sekali. Ditambahkan setelah MVP |

### `works`
| Kolom | Tipe | Aturan |
|---|---|---|
| `id` | teks (UUID) | primary key |
| `type` | teks | `comic`, `novel`, atau `illustration` (penentu jenis karya) |
| `owner_id` | teks | foreign key ke `users.id` |
| `title` | teks | 1-100 karakter |
| `description` | teks | 0-1000 karakter |
| `cover_url` | teks | untuk `comic` dan `novel`, wajib terisi. Kosong (NULL) untuk `illustration`. |
| `published_at` | waktu | UTC, tidak berubah saat Edit |

Index: `published_at` (urutan beranda dan Search), `title` (Search), `owner_id`.

### `chapters`
| Kolom | Tipe | Aturan |
|---|---|---|
| `id` | teks (UUID) | primary key |
| `comic_id` | teks | foreign key ke `works.id` (`type = comic` atau `novel`), hapus berantai. Nama kolom lama; di kode dipanggil `Chapter.work_id` |
| `chapter_number` | angka | otomatis, unik pada pasangan (`comic_id`, `chapter_number`) |
| `title` | teks | 1-100 karakter |
| `published_at` | waktu | UTC, dipakai bagian Bab Baru (bab komik) |
| `content` | teks panjang | isi bab novel, 1-100.000 karakter; kosong (NULL) untuk bab komik. Ditambahkan setelah MVP (dibuat otomatis oleh `add_missing_columns()`) |

Index: `published_at`.

### `comic_images`
| Kolom | Tipe | Aturan |
|---|---|---|
| `id` | teks (UUID) | primary key |
| `chapter_id` | teks | foreign key ke `chapters.id`, hapus berantai |
| `file_url` | teks | lokasi file di `static/uploads/` |
| `position` | angka | urutan baca mulai dari 1, unik pada pasangan (`chapter_id`, `position`) |

Satu bab punya 1-20 baris (dijaga oleh validasi aplikasi).

### `illustration_images`
| Kolom | Tipe | Aturan |
|---|---|---|
| `id` | teks (UUID) | primary key |
| `illustration_id` | teks | foreign key ke `works.id` (hanya `type = illustration`), **unik** (tepat satu gambar), hapus berantai |
| `file_url` | teks | lokasi file di `static/uploads/` |

### `comments`
| Kolom | Tipe | Aturan |
|---|---|---|
| `id` | teks (UUID) | primary key |
| `work_id` | teks | foreign key ke `works.id`, hapus berantai |
| `chapter_id` | teks | foreign key ke `chapters.id`, hapus berantai, **boleh kosong**. Kosong = Comment untuk karya, terisi = Comment untuk bab itu (bab dari karya `work_id`). |
| `user_id` | teks | foreign key ke `users.id` (penulis) |
| `content` | teks | 1-500 karakter |
| `created_at` | waktu | UTC |

Index: (`work_id`, `created_at`), (`chapter_id`, `created_at`), (`parent_id`).

Kolom balasan (setelah MVP):
- `parent_id` (teks, boleh kosong): foreign key ke `comments.id`, hapus berantai. Kosong = komen utama; terisi = balasan untuk komen utama itu (selalu komen utama, balasan hanya satu tingkat).
- `is_deleted` (boolean, default false): true = komen utama yang dihapus padahal punya balasan; isinya dikosongkan dan tampil "Comment ini sudah dihapus".

Kolom `chapter_id`, `parent_id`, dan `is_deleted` ditambahkan setelah MVP. Database lama yang belum punya kolom ini ditambahkan otomatis saat aplikasi dijalankan (`add_missing_columns` di `app/__init__.py`), jadi data lama tidak hilang.

### `likes`
| Kolom | Tipe | Aturan |
|---|---|---|
| `id` | teks (UUID) | primary key |
| `work_id` | teks | foreign key ke `works.id`, hapus berantai |
| `user_id` | teks | foreign key ke `users.id` |
| `created_at` | waktu | UTC |

Batasan unik: (`work_id`, `user_id`), jadi satu pengguna hanya punya satu Like per karya.

### `reports`
| Kolom | Tipe | Aturan |
|---|---|---|
| `id` | teks (UUID) | primary key |
| `work_id` | teks | foreign key ke `works.id`, hapus berantai |
| `chapter_id` | teks | foreign key ke `chapters.id`, hapus berantai, **boleh kosong**. Kosong = Report untuk karya, terisi = Report untuk bab itu (bab dari karya `work_id`). Ditambahkan setelah MVP, otomatis ke database lama lewat `add_missing_columns`. |
| `reporter_id` | teks | foreign key ke `users.id` |
| `reason` | teks | 1-500 karakter |
| `status` | teks | `OPEN` atau `RESOLVED`, default `OPEN` |
| `created_at` | waktu | UTC |

Index: (`status`, `created_at`).

### `notifications` (setelah MVP)
| Kolom | Tipe | Aturan |
|---|---|---|
| `id` | teks (UUID) | primary key |
| `recipient_id` | teks | foreign key ke `users.id` (pemilik karya), hapus berantai |
| `actor_id` | teks | foreign key ke `users.id` (yang Like/Comment), hapus berantai |
| `work_id` | teks | foreign key ke `works.id`, hapus berantai |
| `like_id` | teks | foreign key ke `likes.id`, hapus berantai, boleh kosong. Terisi = notifikasi Like (Unlike ikut menghapusnya) |
| `comment_id` | teks | foreign key ke `comments.id`, hapus berantai, boleh kosong. Terisi = notifikasi Comment (bab-nya dari `comments.chapter_id`) |
| `is_read` | boolean | default false; jadi true saat panel lonceng atau halaman notifikasi dibuka |
| `created_at` | waktu | UTC |

Index: (`recipient_id`, `created_at`). Hapus berantainya dilakukan database (`ON DELETE CASCADE`), bukan relasi ORM.

### `bookmarks` (setelah MVP)
| Kolom | Tipe | Aturan |
|---|---|---|
| `id` | teks (UUID) | primary key |
| `user_id` | teks | foreign key ke `users.id`, hapus berantai |
| `work_id` | teks | foreign key ke `works.id`, hapus berantai |
| `chapter_id` | teks | foreign key ke `chapters.id`, hapus berantai, boleh kosong. Kosong = Bookmark seluruh karya |
| `created_at` | waktu | UTC |

Index: (`user_id`, `created_at`). Tidak dobel dijaga aplikasi (tombol Bookmark bekerja bolak-balik), karena SQLite menganggap dua `NULL` berbeda pada aturan unik.

### `reading_history` (setelah MVP)
| Kolom | Tipe | Aturan |
|---|---|---|
| `id` | teks (UUID) | primary key |
| `user_id` | teks | foreign key ke `users.id`, hapus berantai |
| `chapter_id` | teks | foreign key ke `chapters.id`, hapus berantai; unik pada pasangan (`user_id`, `chapter_id`) |
| `read_at` | waktu | UTC, diperbarui setiap bab dibuka lagi |

Index: (`user_id`, `read_at`).

## File gambar di disk

| Jenis | Folder | Isi |
|---|---|---|
| Sampul komik | `app/static/uploads/covers/` | `works.cover_url` |
| Gambar bab | `app/static/uploads/chapters/` | `comic_images.file_url` |
| Gambar ilustrasi | `app/static/uploads/illustrations/` | `illustration_images.file_url` |

Nama file: UUID acak + ekstensi asli (`.png`, `.jpg`, `.jpeg`). Folder `uploads/` jangan di-commit (masuk `.gitignore`).

Saat Delete karya atau mengganti gambar lewat Edit: data di database diperbarui lebih dulu, baru file lama dihapus dari disk.

## Hal yang harus dijaga aplikasi (bukan oleh database)
- Pengguna yang bukan pemilik dan bukan Admin tidak boleh Edit atau Delete karya.
- `chapters.comic_id` hanya boleh menunjuk ke `works` bertipe `comic`. `illustration_images.illustration_id` hanya ke `works` bertipe `illustration`.
- Satu bab 1-20 gambar, Comment 1-500 karakter, dan batas ukuran file (lihat `business-rules.md`).
- Peran `UPLOADER` diberikan saat Upload pertama berhasil, dan tidak kembali ke `READER`.

---

**Terkait:** [routes](routes.md) · [class-diagram](class-diagram.md) · [sequence-comment](sequence-comment.md) · [sequence-like](sequence-like.md) · [sequence-read](sequence-read.md) · [business-rules](business-rules.md)
