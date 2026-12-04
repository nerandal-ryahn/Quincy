# Sequence Diagram — Report Karya dan Admin Tangani Laporan (Increment 1 / MVP)

> Diagram baru. Dibuat dari aturan proyek: semua user yang login bisa melaporkan karya, dan laporan diteruskan ke Admin.
> `break` = hentikan alur permintaan saat kondisi gagal terpenuhi.
> Setelah MVP (keputusan pemilik): Report juga bisa untuk **satu bab komik**, dari tombol Report di bar bawah halaman baca bab. Alurnya sama persis; bedanya laporan menyimpan bab itu juga, dan setelah terkirim pengguna kembali ke halaman bab.

## 1. Report karya atau bab

```mermaid
sequenceDiagram
    actor P as Pengguna
    participant UI as Antarmuka Quincy
    participant S as Server Quincy
    participant DB as Basis Data

    Note over P,UI: Pelapor adalah Reader atau Uploader
    P->>UI: Pilih Report pada halaman karya
    UI->>S: Periksa status login
    S-->>UI: Status login

    break Belum login (Guest)
        UI-->>P: Arahkan ke halaman Login
    end

    UI-->>P: Tampilkan formulir laporan
    P->>UI: Isi alasan laporan lalu kirim
    UI->>S: Kirim laporan (karya dan alasan)
    S->>S: Validasi sesi dan alasan tidak kosong

    break Alasan kosong atau tidak valid
        S-->>UI: Kirim rincian kesalahan
        UI-->>P: Pertahankan isian, tampilkan kesalahan validasi dalam bahasa Indonesia
    end

    S->>DB: Simpan laporan dengan status OPEN untuk karya terpilih
    DB-->>S: Hasil penyimpanan

    break Penyimpanan gagal atau karya sudah tidak ada
        S-->>UI: Kirim status gagal
        UI-->>P: Tampilkan Failed! dan penjelasan, pertahankan isian
    end

    S-->>UI: Laporan tersimpan
    UI-->>P: Tampilkan Success! dan penjelasan laporan diteruskan ke Admin
```

## 2. Admin menangani laporan

```mermaid
sequenceDiagram
    actor A as Admin
    participant UI as Antarmuka Quincy
    participant S as Server Quincy
    participant DB as Basis Data

    A->>UI: Buka halaman laporan
    UI->>S: Minta daftar laporan
    S->>S: Periksa sesi dan peran Admin

    break Bukan Admin
        S-->>UI: Kirim status ditolak
        UI-->>A: Tampilkan Failed! dan penjelasan tidak punya akses
    end

    S->>DB: Ambil laporan berstatus OPEN beserta karya dan pelapor
    DB-->>S: Daftar laporan, terbaru lebih dulu
    S-->>UI: Daftar laporan
    UI-->>A: Tampilkan daftar laporan

    opt Belum ada laporan
        UI-->>A: Tampilkan keadaan kosong
    end

    A->>UI: Pilih sebuah laporan
    UI-->>A: Tampilkan alasan laporan, pelapor, dan tautan ke karya
    A->>UI: Buka karya yang dilaporkan
    Note over A,UI: Admin membaca karya seperti biasa, lihat sequence-read.md

    alt Admin menghapus karya
        A->>UI: Pilih Delete
        Note over A,DB: Mengikuti sequence-delete.md, laporan terkait ikut terhapus
    else Admin menandai laporan selesai
        A->>UI: Pilih Tandai selesai
        UI->>S: Kirim permintaan tandai selesai
        S->>S: Periksa sesi dan peran Admin
        S->>DB: Ubah status laporan menjadi RESOLVED
        DB-->>S: Hasil pembaruan

        break Pembaruan gagal
            S-->>UI: Kirim status gagal
            UI-->>A: Tampilkan Failed! dan penjelasan
        end

        S-->>UI: Konfirmasi berhasil
        UI-->>A: Tampilkan Success! dan penjelasan, laporan hilang dari daftar OPEN
    end
```

## Aturan
- Hanya Reader dan Uploader yang bisa melaporkan. Guest tidak melihat tombol Report.
- Laporan menunjuk ke satu karya (`Report` ke `Work`), dan kalau dikirim dari halaman bab juga ke bab itu (`Report` ke `Chapter`). Status `OPEN` atau `RESOLVED`.
- Di halaman laporan Admin, laporan bab menampilkan nomor dan judul bab, dengan tombol untuk membuka bab itu.
- Halaman laporan hanya untuk Admin.
- Menghapus karya yang dilaporkan ikut menghapus semua laporan terkait karya itu.

## ASUMSI (belum dikonfirmasi pemilik, ubah kalau salah)
1. Satu pengguna boleh melaporkan karya yang sama lebih dari sekali (belum dibatasi).
2. Admin melihat identitas pelapor dan alasan laporan.
3. Pilihan Admin ada dua: hapus karya, atau tandai laporan selesai (tanpa menghapus). Tidak ada fitur menghubungi uploader atau memberi peringatan.
4. Daftar laporan menampilkan yang `OPEN` saja, terbaru lebih dulu.

---

**Terkait:** [use-case](use-case.md) · [routes](routes.md) · [business-rules](business-rules.md) · [sequence-comment](sequence-comment.md) · [sequence-delete](sequence-delete.md) · [sequence-read](sequence-read.md)
