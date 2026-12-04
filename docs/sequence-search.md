# Sequence Diagram — Search Karya (Increment 1 / MVP)

> Diagram baru. Dibuat dari keputusan pemilik: Search masuk MVP.
> Semua peran (Guest, Reader, Uploader, Admin) boleh Search.

```mermaid
sequenceDiagram
    actor V as Pengunjung
    participant UI as Antarmuka Quincy
    participant S as Server Quincy
    participant DB as Basis Data
    participant FS as Penyimpanan Gambar

    V->>UI: Buka halaman Search
    UI->>S: Minta halaman Search tanpa kata kunci
    S->>DB: Ambil karya terbaru semua jenis, halaman pertama (12 item)
    DB-->>S: Daftar karya dan total
    S-->>UI: Data katalog
    UI->>FS: Muat sampul komik dan preview gambar ilustrasi
    FS-->>UI: File gambar
    UI-->>V: Tampilkan kolom Search, filter Semua / Komik / Ilustrasi, dan daftar karya

    V->>UI: Ketik kata kunci dan pilih filter jenis
    UI->>S: Kirim kata kunci, filter jenis, dan nomor halaman
    S->>S: Rapikan kata kunci (hapus spasi di ujung, batasi 100 karakter)
    S->>DB: Cari karya yang judulnya memuat kata kunci sesuai filter, terbaru lebih dulu
    DB-->>S: Daftar hasil dan total

    alt Ada hasil
        S-->>UI: Hasil pencarian
        UI->>FS: Muat sampul komik dan preview gambar ilustrasi
        FS-->>UI: File gambar
        UI-->>V: Tampilkan hasil pencarian
    else Tidak ada hasil
        S-->>UI: Hasil kosong
        UI-->>V: Tampilkan keadaan kosong dan saran mengubah kata kunci
    end

    opt Pilih halaman hasil lain
        V->>UI: Pilih nomor halaman
        UI->>S: Kirim kata kunci, filter jenis, dan nomor halaman baru
        S-->>UI: Hasil halaman tersebut
        UI-->>V: Tampilkan hasil halaman tersebut
    end

    V->>UI: Pilih sebuah karya
    UI-->>V: Buka halaman komik atau ilustrasi (lihat sequence-read.md)
```

## Aturan
- Pencarian berdasarkan **judul karya** (komik atau ilustrasi), tidak membedakan huruf besar dan kecil, cocok jika judul memuat kata kunci.
- Kata kunci kosong menampilkan katalog semua karya, terbaru lebih dulu.
- Filter jenis: Semua, Komik, Ilustrasi.
- Hasil diurutkan dari `Work.published_at` terbaru, 12 item per halaman.
- Tombol "Lihat semua" di beranda membuka halaman ini dengan filter jenis yang sesuai.

## ASUMSI (belum dikonfirmasi pemilik, ubah kalau salah)
1. Search hanya mencari judul (bukan deskripsi, nama uploader, atau isi bab).
2. Tidak ada saran otomatis (autocomplete) dan tidak ada pencarian typo-tolerant.

---

**Terkait:** [use-case](use-case.md) · [routes](routes.md) · [sequence-read](sequence-read.md)
