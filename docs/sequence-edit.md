# Sequence Diagram — Edit Karya (Increment 1 / MVP)

> Diagram baru. Dibuat dari aturan proyek: yang boleh mengedit karya adalah pemilik karya (Uploader) dan Admin.
> `break` = hentikan alur permintaan saat kondisi gagal terpenuhi.

```mermaid
sequenceDiagram
    actor P as Pengguna
    participant UI as Antarmuka Quincy
    participant S as Server Quincy
    participant FS as Penyimpanan Gambar
    participant DB as Basis Data

    Note over P,UI: Yang boleh mengedit adalah pemilik karya (Uploader) atau Admin
    P->>UI: Pilih Edit pada halaman karya
    UI->>S: Minta formulir edit karya
    S->>DB: Ambil karya beserta pemiliknya
    DB-->>S: Data karya dan pemilik

    break Karya tidak ditemukan
        S-->>UI: Kirim status tidak ditemukan
        UI-->>P: Tampilkan halaman tidak ditemukan
    end
    break Bukan pemilik karya dan bukan Admin
        S-->>UI: Kirim status ditolak
        UI-->>P: Tampilkan Failed! dan penjelasan tidak punya akses
    end

    S-->>UI: Data karya untuk formulir
    UI-->>P: Tampilkan formulir edit yang sudah terisi

    alt Komik
        P->>UI: Ubah judul dan deskripsi, ganti sampul, ubah judul bab, ganti, susun ulang, tambah, atau hapus gambar bab (tetap 1-20 per bab)
    else Ilustrasi
        P->>UI: Ubah judul dan deskripsi, atau ganti gambar (tetap tepat 1 gambar)
    end
    Note over P,UI: Semua gambar berformat PNG, JPG, atau JPEG

    P->>UI: Tekan Save
    UI->>S: Kirim perubahan dan gambar baru (jika ada)
    S->>S: Validasi sesi, hak akses, isian, format, ukuran, jumlah, dan urutan

    break Validasi gagal
        S-->>UI: Kirim rincian kesalahan
        UI-->>P: Pertahankan isian, tampilkan kesalahan validasi dalam bahasa Indonesia
    end

    opt Ada gambar atau sampul baru
        S->>FS: Simpan file baru
        FS-->>S: Hasil simpan dan referensi file
    end

    break Penyimpanan gambar gagal
        S-->>UI: Kirim status gagal
        UI-->>P: Tampilkan Failed! dan penjelasan, pertahankan isian, tawarkan Retry
    end

    S->>DB: Perbarui data karya, referensi gambar, dan urutan
    DB-->>S: Hasil pembaruan

    break Pembaruan data gagal
        S-->>UI: Kirim status gagal
        UI-->>P: Tampilkan Failed! dan penjelasan, pertahankan isian, tawarkan Retry
    end

    opt Ada file lama yang diganti atau dihapus
        S->>FS: Hapus file lama
        FS-->>S: Hasil hapus
    end

    S-->>UI: Konfirmasi berhasil
    UI-->>P: Tampilkan Success! dan penjelasan, lalu halaman karya yang sudah diperbarui
```

## Aturan
- Uploader hanya boleh mengedit karya miliknya sendiri. Admin boleh mengedit semua karya.
- Edit tidak mengubah waktu publikasi (`published_at`) dan tidak mengubah pemilik karya.
- Batas tetap berlaku: 1-20 gambar per bab (komik), tepat 1 gambar (ilustrasi), sampul komik tetap 1 gambar.
- File lama dihapus **setelah** data berhasil diperbarui, supaya kegagalan di tengah jalan tidak membuat karya kehilangan gambar.
- Menambah bab lanjutan bukan bagian dari Edit, lihat `sequence-upload.md`.

## ASUMSI (belum dikonfirmasi pemilik, ubah kalau salah)
1. "Edit" mencakup: judul, deskripsi, sampul (komik), judul bab, serta mengganti, menyusun ulang, menambah, dan menghapus gambar dalam batas yang berlaku.
2. Menghapus satu bab utuh belum ada (hanya hapus seluruh karya, lihat `sequence-delete.md`).

---

**Terkait:** [use-case](use-case.md) · [routes](routes.md) · [sequence-upload](sequence-upload.md) · [sequence-delete](sequence-delete.md)
