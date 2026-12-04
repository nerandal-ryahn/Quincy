# Sequence Diagram — Mengunggah Karya (Increment 1 / MVP)

> Sumber: diagram sekuens dari partner, direvisi mengikuti aturan proyek.
> `break` = hentikan alur permintaan saat kondisi gagal terpenuhi.

```mermaid
sequenceDiagram
    actor P as Pengguna
    participant UI as Antarmuka Quincy
    participant S as Server Quincy
    participant FS as Penyimpanan Gambar
    participant DB as Basis Data

    Note over P,UI: Pengguna yang boleh mengunggah adalah Reader atau Uploader
    P->>UI: Pilih Upload
    UI->>S: Periksa status login
    S-->>UI: Status login

    opt Belum login (Guest)
        UI-->>P: Arahkan ke halaman Login / Sign Up
        Note over P,S: Sign Up dan Login mengikuti sequence-auth.md
    end
    break Belum terautentikasi
        UI-->>P: Tampilkan Failed! dan penjelasan, tetap di halaman Login
    end

    UI-->>P: Tampilkan formulir unggah

    alt Komik baru
        P->>UI: Isi info komik dan bab pertama, pilih sampul, pilih 1-20 gambar, atur urutan
    else Bab lanjutan (hanya jika sudah punya komik)
        P->>UI: Pilih komik sendiri, isi data bab, pilih 1-20 gambar, atur urutan
    else Ilustrasi
        P->>UI: Isi info ilustrasi, pilih tepat 1 gambar
    end
    Note over P,UI: Semua gambar (sampul, bab, ilustrasi) berformat PNG, JPG, atau JPEG

    P->>UI: Tekan Upload
    UI->>S: Kirim jenis karya, data, sampul (komik baru), gambar, dan urutan
    S->>S: Validasi sesi, isian, format, ukuran, jumlah, urutan, sampul (komik baru), dan pemilik komik

    break Validasi gagal
        S-->>UI: Kirim rincian kesalahan
        UI-->>P: Pertahankan isian, tampilkan kesalahan validasi dalam bahasa Indonesia
    end

    S->>FS: Simpan sampul (komik baru) dan gambar
    FS-->>S: Hasil simpan dan referensi file

    break Penyimpanan gambar gagal
        S-->>UI: Kirim status gagal
        UI-->>P: Tampilkan Failed! dan penjelasan, pertahankan isian, tawarkan Retry
    end

    alt Komik baru
        S->>DB: Simpan komik dengan referensi sampul, bab pertama, gambar, urutan, dan waktu publikasi
    else Bab lanjutan
        S->>DB: Simpan bab pada komik terpilih, gambar, urutan, dan waktu publikasi
    else Ilustrasi
        S->>DB: Simpan ilustrasi, satu referensi gambar, dan waktu publikasi
    end
    DB-->>S: Hasil penyimpanan data

    break Penyimpanan data gagal
        S-->>UI: Kirim status gagal
        UI-->>P: Tampilkan Failed! dan penjelasan, pertahankan isian, tawarkan Retry
    end

    opt Peran pengguna masih Reader
        S->>DB: Ubah peran menjadi Uploader
        DB-->>S: Peran diperbarui
    end

    S-->>UI: Konfirmasi berhasil dan identitas publikasi
    UI-->>P: Tampilkan Success! dan penjelasan, lalu halaman karya
    Note over P,DB: Karya muncul di Komik Baru, Bab Baru, atau Ilustrasi Terbaru
```

## Aturan
- Bab lanjutan tersedia hanya untuk komik milik pengguna sendiri dan tidak membuat judul komik baru. Bab lanjutan tidak meminta sampul baru.
- Sampul komik dikirim uploader terpisah dari gambar bab. Ilustrasi tidak punya sampul terpisah (thumbnail = preview gambar ilustrasi).
- "Retry" mengirim ulang permintaan publikasi dengan isian yang sama.
- Teks status memakai pola `Failed!` / `Success!` lalu penjelasan bahasa Indonesia di bawahnya.
- Tidak ada profil, like, komentar, atau pencarian pada MVP.
- Admin tidak mengunggah karya (lihat ASUMSI di `use-case.md`).

---

**Terkait:** [activity-upload](activity-upload.md) · [use-case](use-case.md) · [routes](routes.md) · [business-rules](business-rules.md) · [sequence-auth](sequence-auth.md) · [sequence-edit](sequence-edit.md)
