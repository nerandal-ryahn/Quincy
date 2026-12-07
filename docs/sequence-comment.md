# Sequence Diagram — Comment dan Delete Comment (Increment 1 / MVP)

> Diagram baru. Dibuat dari keputusan pemilik: Comment masuk MVP.
> Comment menempel ke **karya** (komik atau ilustrasi), atau ke **satu bab komik** kalau ditulis di halaman baca bab (keputusan pemilik setelah MVP). Alurnya sama persis; bedanya hanya halaman dan tujuan simpan. Reader, Uploader, dan Admin bisa Comment (Admin ditambahkan setelah MVP).
> `break` = hentikan alur permintaan saat kondisi gagal terpenuhi.

## 1. Comment pada karya

```mermaid
sequenceDiagram
    actor P as Pengguna
    participant UI as Antarmuka Quincy
    participant S as Server Quincy
    participant DB as Basis Data

    P->>UI: Tulis isi Comment pada halaman karya atau halaman baca bab lalu tekan Comment
    UI->>S: Kirim isi Comment dan tujuannya (karya atau bab)
    S->>S: Validasi sesi login dan isi Comment (tidak kosong, 1-500 karakter)

    break Belum login (Guest)
        S-->>UI: Kirim status butuh login
        UI-->>P: Arahkan ke halaman Login
    end
    break Isi Comment tidak valid
        S-->>UI: Kirim rincian kesalahan
        UI-->>P: Pertahankan isi, tampilkan kesalahan validasi dalam bahasa Indonesia
    end

    S->>DB: Simpan Comment untuk karya atau bab terpilih
    DB-->>S: Hasil penyimpanan

    break Penyimpanan gagal atau karya/bab sudah tidak ada
        S-->>UI: Kirim status gagal
        UI-->>P: Tampilkan Failed! dan penjelasan, pertahankan isi, tawarkan Retry
    end

    S-->>UI: Comment tersimpan
    UI-->>P: Tampilkan Comment baru di bagian atas daftar Comment
```

## 2. Delete comment

```mermaid
sequenceDiagram
    actor P as Pengguna
    participant UI as Antarmuka Quincy
    participant S as Server Quincy
    participant DB as Basis Data

    Note over P,UI: Yang boleh menghapus adalah penulis Comment atau Admin
    P->>UI: Pilih Delete pada sebuah Comment
    UI-->>P: Tampilkan dialog konfirmasi

    alt Pengguna membatalkan
        P->>UI: Pilih Cancel
        UI-->>P: Tutup dialog, Comment tidak berubah
    else Pengguna mengonfirmasi
        P->>UI: Pilih Confirm
        UI->>S: Kirim permintaan hapus Comment
        S->>DB: Ambil Comment beserta penulisnya
        DB-->>S: Data Comment dan penulis

        break Comment tidak ditemukan
            S-->>UI: Kirim status tidak ditemukan
            UI-->>P: Tampilkan Failed! dan penjelasan Comment sudah tidak ada
        end
        break Bukan penulis Comment dan bukan Admin
            S-->>UI: Kirim status ditolak
            UI-->>P: Tampilkan Failed! dan penjelasan tidak punya akses
        end

        S->>DB: Hapus Comment
        DB-->>S: Hasil penghapusan

        break Penghapusan gagal
            S-->>UI: Kirim status gagal
            UI-->>P: Tampilkan Failed! dan penjelasan, Comment tidak terhapus
        end

        S-->>UI: Comment terhapus
        UI-->>P: Hapus Comment dari daftar
    end
```

## Aturan
- Comment berupa teks biasa, 1-500 karakter, tanpa balasan, tidak bisa diedit (hanya bisa dihapus).
- Guest hanya melihat daftar Comment, tidak melihat formulir Comment.
- Daftar Comment diurutkan dari yang terbaru, 20 per halaman.
- Penulis boleh menghapus Comment miliknya. Admin boleh menghapus semua Comment.
- Aksi ringan: tidak ada banner `Success!`. Daftar Comment cukup diperbarui. Kegagalan memakai `Failed!`.
- Menghapus karya ikut menghapus semua Comment pada karya itu, termasuk Comment di bab-babnya.
- Comment bab hanya tampil di halaman bab itu. Halaman komik hanya menampilkan Comment untuk karya.
- Setelah Comment atau Delete comment, pengguna kembali ke halaman asal Comment (halaman karya atau halaman bab).

## ASUMSI (belum dikonfirmasi pemilik, ubah kalau salah)
1. (Sudah diputuskan pemilik) Comment bisa per karya atau per bab.
2. Tidak ada balasan Comment, Like pada Comment, atau edit Comment.
3. Admin boleh menulis Comment seperti Reader, dan tetap boleh menghapus Comment siapa pun.
4. Balasan (setelah MVP) memakai alur yang sama lewat `POST /comments/<id>/reply`: balasan disimpan dengan `parent_id` = komen utama, lalu notifikasi dikirim ke pemilik karya dan penulis komen yang dibalas. Detail di `business-rules.md` bagian 5 dan 13.
4. Comment tidak bisa di-Report (Report hanya untuk karya).

---

**Terkait:** [use-case](use-case.md) · [routes](routes.md) · [database](database.md) · [sequence-like](sequence-like.md) · [sequence-report](sequence-report.md)
