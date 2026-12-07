# Use Case — Quincy (Increment 1 / MVP)

> Sumber: diagram use case dari partner, direvisi mengikuti aturan proyek.
> Mermaid belum punya tipe diagram use case, jadi digambar dengan `flowchart`: segi enam = aktor, oval = use case.

```mermaid
flowchart LR
    Guest{{"Guest<br/>(tanpa akun atau<br/>email non-kampus)"}}
    Reader{{"Reader<br/>(sudah login)"}}
    Uploader{{"Uploader<br/>(Reader yang sudah<br/>pernah Upload)"}}
    Admin{{"Admin"}}

    Uploader -. "mewarisi semua hak" .-> Reader

    subgraph SISTEM["Sistem Quincy"]
        direction TB
        UC1(["Lihat beranda"])
        UC2(["Baca komik"])
        UC3(["Lihat ilustrasi"])
        UC14(["Search karya"])
        UC4(["Sign Up"])
        UC5(["Login"])
        UC6(["Log Out"])
        UC7(["Upload komik baru"])
        UC8(["Upload ilustrasi"])
        UC10(["Upload bab lanjutan"])
        UC15(["Like karya"])
        UC16(["Comment dan balas Comment pada karya atau bab"])
        UC18(["Lihat Profile"])
        UC19(["Lihat Profile pengguna lain"])
        UC20(["Ganti foto profil"])
        UC21(["Ubah username"])
        UC22(["Baca novel"])
        UC23(["Upload novel baru"])
        UC24(["Lihat notifikasi"])
        UC25(["Bookmark karya atau bab"])
        UC26(["Lihat History baca"])
        UC27(["Lihat daftar user"])
        UC17(["Delete comment"])
        UC9(["Report karya atau bab"])
        UC11(["Edit karya"])
        UC12(["Delete karya"])
        UC13(["Tangani laporan"])
    end

    Guest --- UC1 & UC2 & UC22 & UC3 & UC14 & UC4 & UC5 & UC19
    Reader & Admin --- UC1 & UC2 & UC22 & UC3 & UC14 & UC6 & UC18 & UC19 & UC20 & UC21 & UC15 & UC16 & UC24 & UC25 & UC26
    Reader --- UC7 & UC23 & UC8 & UC17 & UC9
    Uploader --- UC10 & UC11 & UC12
    Admin --- UC11 & UC12 & UC17 & UC13 & UC27

    classDef actor fill:#e8f0fe,stroke:#3b5b92,color:#1a2740
    classDef read fill:#f4f8ff,stroke:#3b5b92,color:#1a2740
    classDef write fill:#e9f6ef,stroke:#1f7a4d,color:#1a2740
    class Guest,Reader,Uploader,Admin actor
    class UC1,UC2,UC22,UC3,UC14,UC4,UC5,UC6,UC18,UC19,UC24,UC26,UC27 read
    class UC7,UC23,UC8,UC10,UC15,UC16,UC17,UC9,UC11,UC12,UC13,UC20,UC21,UC25 write
```

## Peran dan hak akses

| Use case | Guest | Reader | Uploader | Admin |
|---|:-:|:-:|:-:|:-:|
| Lihat beranda | Ya | Ya | Ya | Ya |
| Baca komik | Ya | Ya | Ya | Ya |
| Baca novel (termasuk Setting baca) | Ya | Ya | Ya | Ya |
| Lihat ilustrasi | Ya | Ya | Ya | Ya |
| Search karya | Ya | Ya | Ya | Ya |
| Sign Up | Ya (hanya email kampus) | - | - | - |
| Login | Ya (hanya email kampus) | - | - | - |
| Log Out | - | Ya | Ya | Ya |
| Lihat Profile | - | Ya | Ya | Ya |
| Lihat Profile pengguna lain (klik nama) | Ya | Ya | Ya | Ya |
| Ganti foto profil | - | Ya | Ya | Ya |
| Ubah username | - | Ya | Ya | Ya |
| Upload komik baru (dengan sampul) | - | Ya | Ya | - |
| Upload novel baru (dengan sampul) | - | Ya | Ya | - |
| Upload ilustrasi | - | Ya | Ya | - |
| Upload bab lanjutan | - | - | Ya (komik/novel sendiri) | - |
| Like karya | - | Ya | Ya | Ya |
| Comment dan balas Comment pada karya atau bab | - | Ya | Ya | Ya |
| Delete comment | - | Ya (comment sendiri) | Ya (comment sendiri) | Ya (semua comment) |
| Report karya atau bab | - | Ya | Ya | - |
| Edit karya | - | - | Ya (karya sendiri) | Ya (semua karya) |
| Delete karya | - | - | Ya (karya sendiri) | Ya (semua karya) |
| Tangani laporan | - | - | - | Ya |
| Lihat notifikasi (Like/Comment di karya sendiri) | - (ke Login) | Ya | Ya | Ya |
| Bookmark karya atau bab | - (ke Login) | Ya | Ya | Ya |
| Lihat History baca | - (ke Login) | Ya | Ya | Ya |
| Halaman Setting (menu History, Bookmark, Log Out) | Ya (History/Bookmark ke Login) | Ya | Ya | Ya |
| Lihat daftar user | - | - | - | Ya |

Catatan tabel: "-" pada Sign Up/Login berarti aktor itu sudah login. Akun Admin masuk lewat formulir Login yang sama.

## Referensi alur

| Use case | Diagram alur |
|---|---|
| Sign Up, Login, Log Out, akses Guest | `sequence-auth.md` |
| Lihat beranda, Baca komik, Lihat ilustrasi | `sequence-read.md` |
| Search karya | `sequence-search.md` |
| Upload komik baru, Upload ilustrasi, Upload bab lanjutan | `activity-upload.md`, `sequence-upload.md` |
| Like karya | `sequence-like.md` |
| Comment pada karya atau bab, Delete comment | `sequence-comment.md` |
| Lihat Profile, Lihat Profile pengguna lain, Ganti foto profil, Ubah username | `business-rules.md` bagian 1 dan 11 |
| Baca novel, Upload novel baru (alurnya sama dengan komik, isi bab berupa teks) | `business-rules.md` bagian 3 dan 12 |
| Lihat notifikasi | `business-rules.md` bagian 13 |
| Bookmark karya atau bab, Lihat History baca, Setting | `business-rules.md` bagian 14 |
| Lihat daftar user | `business-rules.md` bagian 15 |
| Edit karya | `sequence-edit.md` |
| Delete karya | `sequence-delete.md` |
| Report karya atau bab, Tangani laporan | `sequence-report.md` |

## Aturan peran
- **Guest**: pengunjung tanpa akun, tidak disimpan di database. Hanya boleh membaca, melihat karya, dan Search. Tidak boleh Upload, Like, atau Comment. Email yang bukan email kampus mahasiswa tidak bisa membuat akun, jadi hanya bisa menjadi Guest.
- **Reader**: pengguna yang sudah login memakai email kampus mahasiswa (`<NIM 12 digit>@mhs.uin-antasari.ac.id`). Boleh membaca, Upload, Like, Comment, dan Report.
- **Uploader**: Reader yang sudah Upload karya. Mendapat fitur tambahan: Upload bab lanjutan, Edit, dan Delete karya miliknya.
- **Admin**: boleh Delete dan Edit semua karya, Like dan Comment di semua karya, Delete semua comment, dan menangani laporan.
- Dua jenis karya: **Komik** (1-20 gambar per bab, plus sampul yang dikirim uploader terpisah) dan **Ilustrasi** (tepat 1 gambar, thumbnail = preview gambar itu sendiri). Urutan gambar diatur uploader.
- Semua use case di sisi hijau memerlukan login.
- Tidak boleh ada role selain empat di atas kecuali diminta pemilik proyek.
- Fitur di luar diagram ini (contoh: Login dengan Google, Fav, pengaturan) tidak dibuat.

## ASUMSI (belum dikonfirmasi pemilik, ubah kalau salah)
1. Reader otomatis menjadi Uploader saat Upload pertamanya berhasil. Peran disimpan di `User.role` dan tidak kembali ke Reader walau semua karyanya dihapus.
2. Admin tidak Upload dan tidak Report. Admin boleh Like dan Comment (keputusan pemilik setelah MVP). Akun Admin dibuat manual oleh pemilik proyek, bukan lewat Sign Up.
3. Report hanya bisa dibuat Reader dan Uploader. Admin menangani laporan: melihat daftar laporan, membuka karya yang dilaporkan, lalu Delete karya atau menandai laporan selesai. Report hanya untuk karya, bukan untuk comment.
4. Comment, Like, dan Search masuk MVP (keputusan pemilik). Detailnya (Like menempel ke **karya**, Comment ke karya atau ke satu bab (keputusan pemilik setelah MVP), Comment tanpa balasan) diputuskan tim, lihat `business-rules.md`.
5. Log Out ditambahkan karena fitur login pasti memerlukan logout.
6. "Delete karya" menghapus seluruh karya beserta sampul, bab, gambar, Comment, Like, dan laporan terkait. Hapus satu bab belum ada. "Edit karya" mencakup judul, deskripsi, ganti sampul (komik), serta mengganti, menyusun ulang, menambah, atau menghapus gambar dalam batas 1-20 per bab (komik) atau mengganti gambar (ilustrasi).
7. Halaman pertama saat web dibuka adalah **Beranda** (tanpa login wall). Guest langsung bisa membaca, dan tombol Login / Sign Up tersedia di Beranda.

---

**Terkait:** [business-rules](business-rules.md) · [routes](routes.md) · [sequence-auth](sequence-auth.md) · [sequence-comment](sequence-comment.md) · [sequence-delete](sequence-delete.md) · [sequence-edit](sequence-edit.md) · [sequence-like](sequence-like.md) · [sequence-read](sequence-read.md) · [sequence-report](sequence-report.md) · [sequence-search](sequence-search.md) · [sequence-upload](sequence-upload.md) · [activity-upload](activity-upload.md)
