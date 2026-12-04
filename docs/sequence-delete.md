# Sequence Diagram — Delete Karya (Increment 1 / MVP)

> Diagram baru. Dibuat dari aturan proyek: Admin boleh menghapus semua karya, Uploader boleh menghapus karya miliknya sendiri.
> `break` = hentikan alur permintaan saat kondisi gagal terpenuhi.

```mermaid
sequenceDiagram
    actor P as Pengguna
    participant UI as Antarmuka Quincy
    participant S as Server Quincy
    participant FS as Penyimpanan Gambar
    participant DB as Basis Data

    Note over P,UI: Yang boleh menghapus adalah pemilik karya (Uploader) atau Admin
    P->>UI: Pilih Delete pada halaman karya
    UI-->>P: Tampilkan dialog konfirmasi hapus

    alt Pengguna membatalkan
        P->>UI: Pilih Cancel
        UI-->>P: Tutup dialog, karya tidak berubah
    else Pengguna mengonfirmasi
        P->>UI: Pilih Confirm
        UI->>S: Kirim permintaan hapus
        S->>DB: Ambil karya, pemilik, dan daftar file gambarnya
        DB-->>S: Data karya, pemilik, dan daftar file

        break Karya tidak ditemukan
            S-->>UI: Kirim status tidak ditemukan
            UI-->>P: Tampilkan halaman tidak ditemukan
        end
        break Bukan pemilik karya dan bukan Admin
            S-->>UI: Kirim status ditolak
            UI-->>P: Tampilkan Failed! dan penjelasan tidak punya akses
        end

        S->>DB: Hapus karya beserta bab, data gambar, Comment, Like, dan laporan terkait
        DB-->>S: Hasil penghapusan

        break Penghapusan data gagal
            S-->>UI: Kirim status gagal
            UI-->>P: Tampilkan Failed! dan penjelasan, karya tidak terhapus
        end

        S->>FS: Hapus file sampul dan gambar karya
        FS-->>S: Hasil hapus file
        Note over S,FS: Jika hapus file gagal, karya tetap terhapus dari database dan kegagalan dicatat di log server

        S-->>UI: Konfirmasi berhasil
        UI-->>P: Tampilkan Success! dan penjelasan, lalu arahkan ke beranda
    end
```

## Aturan
- Uploader hanya boleh menghapus karya miliknya sendiri. Admin boleh menghapus semua karya.
- Selalu ada dialog konfirmasi sebelum menghapus. Penghapusan tidak bisa dibatalkan setelah dikonfirmasi.
- Menghapus karya ikut menghapus semua bab, data gambar, sampul (komik), Comment, Like, dan laporan (`Report`) terkait, termasuk file-nya di penyimpanan.
- Data di database dihapus lebih dulu, baru file gambar. Dengan begitu kegagalan hapus file tidak membuat karya "setengah terhapus" di sisi pembaca.
- Peran Uploader tidak kembali ke Reader walau semua karyanya terhapus.
- Admin yang menghapus karya dari halaman laporan memakai alur yang sama (lihat `sequence-report.md`).

---

**Terkait:** [use-case](use-case.md) · [routes](routes.md) · [business-rules](business-rules.md) · [sequence-edit](sequence-edit.md) · [sequence-report](sequence-report.md)
