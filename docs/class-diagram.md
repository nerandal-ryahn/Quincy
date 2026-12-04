# Class Diagram — Quincy (Increment 1 / MVP)

> Sumber: diagram kelas dari partner, direvisi mengikuti aturan proyek.
> Nama class dan atribut memakai **bahasa Inggris** (`snake_case` untuk atribut) karena konvensi proyek mewajibkan nama kode berbahasa Inggris. Tabel padanannya ada di bawah.

```mermaid
classDiagram
    direction TB

    class UserRole {
        <<enumeration>>
        READER
        UPLOADER
        ADMIN
    }

    class ReportStatus {
        <<enumeration>>
        OPEN
        RESOLVED
    }

    class User {
        id : UUID
        username : String
        campus_email : String
        password_hash : String
        role : UserRole
        created_at : DateTime
        avatar_url : String
    }

    class Work {
        <<abstract>>
        id : UUID
        title : String
        description : String
        published_at : DateTime
    }

    class Comic {
        cover_url : String
    }
    class Illustration

    class Chapter {
        id : UUID
        chapter_number : Integer
        title : String
        published_at : DateTime
    }

    class ComicImage {
        id : UUID
        file_url : String
        position : Integer
    }

    class IllustrationImage {
        id : UUID
        file_url : String
    }

    class Comment {
        id : UUID
        content : String
        created_at : DateTime
    }

    class Like {
        id : UUID
        created_at : DateTime
    }

    class Report {
        id : UUID
        reason : String
        status : ReportStatus
        created_at : DateTime
    }

    User "1" --> "0..*" Work : uploads
    Work <|-- Comic
    Work <|-- Illustration
    Comic "1" *-- "1..*" Chapter : has
    Chapter "1" *-- "1..20" ComicImage : contains
    Illustration "1" *-- "1" IllustrationImage : has
    User "1" --> "0..*" Comment : writes
    Work "1" *-- "0..*" Comment : has
    Chapter "1" *-- "0..*" Comment : has
    User "1" --> "0..*" Like : gives
    Work "1" *-- "0..*" Like : receives
    User "1" --> "0..*" Report : submits
    Work "1" --> "0..*" Report : receives
    Chapter "1" --> "0..*" Report : receives
    User ..> UserRole
    Report ..> ReportStatus
```

## Padanan nama (diagram asli partner ke nama di kode)

| Diagram asli | Nama di kode | Atribut asli ke nama di kode |
|---|---|---|
| Pengguna | `User` | namaPengguna ke `username`, emailKampus ke `campus_email`, passwordHash ke `password_hash`, tanggalDaftar ke `created_at` |
| Karya | `Work` | judul ke `title`, deskripsi ke `description`, tanggalPublikasi ke `published_at` |
| Komik | `Comic` | (baru) `cover_url` untuk sampul |
| Ilustrasi | `Illustration` | - |
| Bab | `Chapter` | nomorBab ke `chapter_number`, judulBab ke `title`, tanggalPublikasi ke `published_at` |
| GambarKomik | `ComicImage` | urlFile ke `file_url`, urutan ke `position` |
| GambarIlustrasi | `IllustrationImage` | urlFile ke `file_url` |
| (baru) | `UserRole`, `Report`, `ReportStatus` | dari keputusan pemilik: role, dan report konten |
| (baru) | `Comment`, `Like` | dari keputusan pemilik: Comment dan Like masuk MVP |

## Aturan struktur data
- `Work` adalah abstract. Yang dibuat nyata hanya `Comic` dan `Illustration`.
- Satu `Comic` punya minimal 1 `Chapter`. Satu `Chapter` punya 1-20 `ComicImage`. Satu `Illustration` punya tepat 1 `IllustrationImage`.
- **Sampul komik** (`Comic.cover_url`) adalah satu gambar yang dikirim uploader terpisah dari gambar bab. Sistem tidak menentukan sampul.
- **Ilustrasi tidak punya sampul terpisah.** Thumbnail ilustrasi adalah preview dari `IllustrationImage.file_url` itu sendiri, jadi tidak ada kolom thumbnail di `Illustration`.
- `ComicImage.position` menentukan urutan baca dan diatur uploader.
- `Chapter.published_at` dipakai bagian "Bab Baru" di beranda, `Work.published_at` dipakai "Komik Baru" dan "Ilustrasi Terbaru".
- `Like` menempel ke `Work` (komik atau ilustrasi), bukan ke `Chapter`.
- `Comment` selalu menempel ke `Work`. Kalau Comment ditulis di halaman baca bab, ia juga menempel ke `Chapter` itu (`chapter` terisi); Comment untuk karya `chapter`-nya kosong.
- Satu pengguna hanya boleh punya **satu** `Like` per `Work` (unik pada pasangan pengguna dan karya). Like bisa dibatalkan (Unlike) dengan menghapus barisnya.
- `Comment.content` berupa teks biasa, 1-500 karakter, tanpa balasan.
- File gambar (sampul, gambar bab, gambar ilustrasi) hanya PNG, JPG, JPEG.
- Kardinalitas berlaku untuk karya yang sudah dipublikasikan.
- ID bertipe UUID. SQLite tidak punya tipe UUID, jadi simpan sebagai teks.
- Menghapus `Work` ikut menghapus `Chapter`, data gambar, sampul, `Comment`, `Like`, dan `Report` terkait (serta file gambarnya di penyimpanan).
- `User.avatar_url` (foto profil) ditambahkan setelah MVP atas keputusan pemilik; kosong berarti tampil ikon orang.
- Fitur di luar MVP (Fav, balasan Comment, Like pada Comment, notifikasi) tidak ada di model ini.

## ASUMSI (belum dikonfirmasi pemilik, ubah kalau salah)
1. `User.role` disimpan di database (READER, UPLOADER, ADMIN). Guest tidak disimpan.
2. `Report` selalu menunjuk ke `Work`. Report yang dikirim dari halaman baca bab juga menunjuk ke `Chapter` itu (keputusan pemilik setelah MVP). Tidak ada Report untuk comment. Alur: status `OPEN`, lalu `RESOLVED` setelah ditangani Admin.
3. Sampul wajib diisi saat komik baru dibuat, dan uploader bisa menggantinya lewat Edit. Format PNG, JPG, JPEG.
4. Login memakai `campus_email` dan password.
5. `Like` menempel ke karya (bukan per bab). `Comment` bisa per karya atau per bab (keputusan pemilik setelah MVP).

---

**Terkait:** [database](database.md)
