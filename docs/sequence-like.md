# Sequence Diagram — Like Karya (Increment 1 / MVP)

> Diagram baru. Dibuat dari keputusan pemilik: Like masuk MVP.
> Like berlaku untuk **karya** (komik atau ilustrasi). Reader, Uploader, dan Admin bisa Like (Admin ditambahkan setelah MVP).
> `break` = hentikan alur permintaan saat kondisi gagal terpenuhi.

```mermaid
sequenceDiagram
    actor P as Pengguna
    participant UI as Antarmuka Quincy
    participant S as Server Quincy
    participant DB as Basis Data

    P->>UI: Tekan Like pada halaman karya
    UI->>S: Kirim permintaan Like untuk karya terpilih
    S->>S: Periksa sesi login

    break Belum login (Guest)
        S-->>UI: Kirim status butuh login
        UI-->>P: Arahkan ke halaman Login
    end

    S->>DB: Cek apakah pengguna sudah Like karya ini
    DB-->>S: Status Like saat ini

    alt Belum di-Like
        S->>DB: Simpan Like
    else Sudah di-Like
        S->>DB: Hapus Like (Unlike)
    end
    DB-->>S: Hasil penyimpanan

    break Penyimpanan gagal atau karya sudah tidak ada
        S-->>UI: Kirim status gagal
        UI-->>P: Tampilkan Failed! dan penjelasan, tampilan Like tidak berubah
    end

    S->>DB: Hitung jumlah Like karya
    DB-->>S: Jumlah Like
    S-->>UI: Status Like baru dan jumlah Like
    UI-->>P: Perbarui tombol Like dan jumlah Like
```

## Aturan
- Satu pengguna hanya bisa punya satu Like per karya. Menekan Like lagi membatalkannya (Unlike).
- Guest hanya melihat jumlah Like, tidak melihat tombol Like.
- Aksi ringan: tidak ada banner `Success!`. Tampilan tombol dan jumlah cukup diperbarui. Kegagalan memakai `Failed!`.
- Database menjamin satu Like per pasangan pengguna dan karya (batasan unik), jadi tekan ganda tidak membuat Like ganda.
- Admin juga bisa Like (keputusan pemilik setelah MVP).

## ASUMSI (belum dikonfirmasi pemilik, ubah kalau salah)
1. Like hanya untuk karya, tidak untuk Comment.
2. Pembaruan tampilan boleh lewat muat ulang halaman (form POST lalu redirect), tidak wajib tanpa muat ulang (JavaScript).

---

**Terkait:** [use-case](use-case.md) · [routes](routes.md) · [database](database.md) · [sequence-read](sequence-read.md) · [sequence-comment](sequence-comment.md)
