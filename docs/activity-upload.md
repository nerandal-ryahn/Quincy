# Activity Diagram — Mengunggah Karya (Increment 1 / MVP)

> Sumber: diagram aktivitas dari partner, direvisi mengikuti aturan proyek.
> Mermaid tidak punya swimlane, jadi dua lajur digambar sebagai dua `subgraph`.

```mermaid
flowchart TD
    Start(("Mulai"))
    Done(("Selesai"))

    subgraph U["PENGGUNA"]
        A1["Pilih Upload"]
        A2["Sign Up jika perlu, lalu Login"]
        A3["Pilih jenis karya"]
        A4{"Jenis karya?"}
        A5{"Komik baru?"}
        A6["Isi informasi komik dan bab pertama"]
        A6b["Pilih sampul komik (1 gambar PNG / JPG / JPEG)"]
        A7["Pilih komik sendiri, isi data bab lanjutan"]
        A8["Pilih 1-20 gambar PNG / JPG / JPEG"]
        A9["Atur urutan gambar"]
        A10["Isi informasi ilustrasi"]
        A11["Pilih 1 gambar PNG / JPG / JPEG"]
        A12["Tekan Upload"]
        A13["Perbaiki isian / gambar"]
    end

    subgraph S["SISTEM QUINCY"]
        B1["Periksa status login"]
        B2{"Sudah login?"}
        B3["Arahkan ke halaman Login / Sign Up"]
        B4{"Login berhasil?"}
        B5["Tampilkan formulir unggah"]
        B6["Validasi sesi, isian, format, ukuran, jumlah, urutan, sampul (komik baru), dan pemilik komik"]
        B7{"Data valid?"}
        B8["Tampilkan kesalahan validasi"]
        B9["Simpan gambar dan data, terbitkan jika lengkap"]
        B10{"Penyimpanan berhasil?"}
        B11["Tampilkan Failed! dan penjelasan, pertahankan isian, tawarkan Retry"]
        B12{"Peran masih Reader?"}
        B13["Ubah peran menjadi Uploader"]
        B14["Tampilkan Success! dan penjelasan, karya muncul di beranda"]
    end

    Start --> A1 --> B1 --> B2
    B2 -->|Belum| B3
    B3 --> A2 --> B4
    B2 -->|Sudah| B5
    B4 -->|Ya| B5
    B4 -->|"Tidak (tetap di halaman Login, tampilkan Failed! dan penjelasan)"| A2
    B5 --> A3 --> A4
    A4 -->|Komik| A5
    A4 -->|Ilustrasi| A10
    A5 -->|Ya| A6
    A5 -->|"Tidak (hanya jika sudah punya komik)"| A7
    A6 --> A6b --> A8
    A7 --> A8
    A8 --> A9 --> A12
    A10 --> A11 --> A12
    A12 --> B6 --> B7
    B7 -->|Tidak| B8 --> A13 --> A12
    B7 -->|Ya| B9 --> B10
    B10 -->|Tidak| B11
    B11 -->|Retry| B6
    B10 -->|Ya| B12
    B12 -->|Ya| B13 --> B14
    B12 -->|Tidak| B14
    B14 --> Done
```

## Aturan
- Mengunggah wajib login. Guest diarahkan ke halaman Login / Sign Up (lihat `sequence-auth.md`).
- Komik: 1-20 gambar per bab, plus **sampul** (1 gambar) yang dikirim uploader terpisah. Sampul hanya diminta saat membuat komik baru, tidak untuk bab lanjutan.
- Ilustrasi: tepat 1 gambar. **Tidak ada upload thumbnail terpisah**, thumbnail adalah preview gambar ilustrasi itu sendiri.
- Format semua gambar hanya PNG, JPG, JPEG. Urutan gambar bab diatur uploader.
- Bab lanjutan hanya untuk komik milik sendiri, jadi pilihan ini hanya relevan untuk pengguna yang sudah punya komik (Uploader).
- Saat validasi atau penyimpanan gagal, isian tetap dipertahankan.
- Teks status memakai pola `Failed!` / `Success!` lalu penjelasan bahasa Indonesia di bawahnya. Kesalahan validasi isian memakai bahasa Indonesia.
- Setelah publikasi pertama berhasil, peran Reader berubah menjadi Uploader (lihat ASUMSI di `use-case.md`).
- Batas ukuran file: sampul maks 2 MB, gambar bab maks 5 MB, ilustrasi maks 10 MB, total maks 40 MB per sekali Upload (detail di `business-rules.md`).

---

**Terkait:** [sequence-upload](sequence-upload.md) · [business-rules](business-rules.md) · [sequence-auth](sequence-auth.md) · [use-case](use-case.md)
