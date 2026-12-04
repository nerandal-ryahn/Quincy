# Sequence Diagram — Membaca dan Melihat Karya (Increment 1 / MVP)

> Diagram baru (sebelumnya belum ada). Dibuat dari aturan proyek dan use case.
> Semua peran (Guest, Reader, Uploader, Admin) boleh membaca dan melihat karya, tanpa login.
> Like, Comment, dan Report ada di halaman karya (detail komik atau halaman ilustrasi), bukan di halaman baca bab. Alurnya ada di `sequence-like.md`, `sequence-comment.md`, dan `sequence-report.md`.

## 1. Lihat beranda

```mermaid
sequenceDiagram
    actor V as Pengunjung
    participant UI as Antarmuka Quincy
    participant S as Server Quincy
    participant DB as Basis Data
    participant FS as Penyimpanan Gambar

    V->>UI: Buka beranda
    UI->>S: Minta data beranda
    S->>DB: Ambil komik terbaru, bab terbaru, dan ilustrasi terbaru (6 item per bagian)
    DB-->>S: Tiga daftar, masing-masing diurutkan dari publikasi terbaru
    S-->>UI: Data beranda
    UI-->>V: Tampilkan bagian Komik Baru, Bab Baru, dan Ilustrasi Terbaru
    UI->>FS: Muat sampul komik dan preview gambar ilustrasi
    FS-->>UI: File gambar

    opt Belum ada karya
        UI-->>V: Tampilkan keadaan kosong
    end
    opt Pilih Lihat semua pada Komik atau Ilustrasi
        V->>UI: Pilih Lihat semua
        UI-->>V: Buka halaman Search dengan filter jenis yang sesuai (lihat sequence-search.md)
    end
```

## 2. Baca komik

```mermaid
sequenceDiagram
    actor V as Pengunjung
    participant UI as Antarmuka Quincy
    participant S as Server Quincy
    participant DB as Basis Data
    participant FS as Penyimpanan Gambar

    V->>UI: Pilih sebuah komik
    UI->>S: Minta halaman komik
    S->>DB: Ambil komik, pengunggah, sampul, daftar bab, jumlah Like, status Like pengguna (jika login), dan Comment terbaru
    DB-->>S: Data komik, daftar bab urut nomor bab, jumlah Like, status Like, dan daftar Comment

    break Komik tidak ditemukan
        S-->>UI: Kirim status tidak ditemukan
        UI-->>V: Tampilkan halaman tidak ditemukan
    end

    S-->>UI: Data halaman komik
    UI->>FS: Muat sampul komik
    FS-->>UI: File sampul
    UI-->>V: Tampilkan detail komik (sampul, daftar bab, jumlah Like) dan daftar Comment

    opt Pengguna login sebagai Reader atau Uploader
        UI-->>V: Tampilkan tombol Like, formulir Comment, dan tombol Report
    end
    opt Pengguna adalah pemilik karya atau Admin
        UI-->>V: Tampilkan tombol Edit dan Delete
    end
    opt Pengguna adalah penulis Comment atau Admin
        UI-->>V: Tampilkan tombol Delete pada Comment tersebut
    end

    V->>UI: Pilih sebuah bab
    UI->>S: Minta isi bab
    S->>DB: Ambil gambar bab
    DB-->>S: Referensi gambar urut posisi

    break Bab tidak ditemukan
        S-->>UI: Kirim status tidak ditemukan
        UI-->>V: Tampilkan halaman tidak ditemukan
    end

    S-->>UI: Isi bab
    UI->>FS: Muat gambar sesuai urutan
    FS-->>UI: File gambar
    UI-->>V: Tampilkan gambar bab berurutan
```

## 3. Lihat ilustrasi

```mermaid
sequenceDiagram
    actor V as Pengunjung
    participant UI as Antarmuka Quincy
    participant S as Server Quincy
    participant DB as Basis Data
    participant FS as Penyimpanan Gambar

    V->>UI: Pilih sebuah ilustrasi
    UI->>S: Minta halaman ilustrasi
    S->>DB: Ambil ilustrasi, pengunggah, gambar, jumlah Like, status Like pengguna (jika login), dan Comment terbaru
    DB-->>S: Data ilustrasi, referensi gambar, jumlah Like, status Like, dan daftar Comment

    break Ilustrasi tidak ditemukan
        S-->>UI: Kirim status tidak ditemukan
        UI-->>V: Tampilkan halaman tidak ditemukan
    end

    S-->>UI: Data halaman ilustrasi
    UI->>FS: Muat gambar
    FS-->>UI: File gambar
    UI-->>V: Tampilkan ilustrasi, jumlah Like, dan daftar Comment

    opt Pengguna login sebagai Reader atau Uploader
        UI-->>V: Tampilkan tombol Like, formulir Comment, dan tombol Report
    end
    opt Pengguna adalah pemilik karya atau Admin
        UI-->>V: Tampilkan tombol Edit dan Delete
    end
    opt Pengguna adalah penulis Comment atau Admin
        UI-->>V: Tampilkan tombol Delete pada Comment tersebut
    end
```

## Aturan
- Beranda punya tiga bagian: **Komik Baru** (urut `Work.published_at`), **Bab Baru** (urut `Chapter.published_at`), **Ilustrasi Terbaru** (urut `Work.published_at`). Semuanya dari yang terbaru, 6 item per bagian.
- Kartu komik menampilkan **sampul** (`Comic.cover_url`). Kartu ilustrasi menampilkan **preview gambar ilustrasi itu sendiri** sebagai thumbnail.
- Gambar bab ditampilkan berurutan menurut `ComicImage.position`. Bentuk tampilan (per halaman atau scroll) mengikuti desain, datanya sama.
- Daftar Comment diurutkan dari yang terbaru, 20 per halaman.
- Guest melihat jumlah Like dan daftar Comment, tapi tidak melihat tombol Like, formulir Comment, atau tombol Report.
- Tombol Edit dan Delete karya hanya untuk pemilik karya dan Admin (lihat `sequence-edit.md` dan `sequence-delete.md`).

---

**Terkait:** [use-case](use-case.md) · [routes](routes.md) · [database](database.md) · [sequence-search](sequence-search.md) · [sequence-like](sequence-like.md) · [sequence-comment](sequence-comment.md) · [sequence-delete](sequence-delete.md) · [sequence-edit](sequence-edit.md)
