# Sequence Diagram — Akses Akun: Guest, Sign Up, Login, Log Out (Increment 1 / MVP)

> Diagram baru (sebelumnya belum ada). Dibuat dari aturan proyek.
> Istilah `Login`, `Sign Up`, `Log Out`, `Retry` tetap bahasa Inggris dan teks status memakai pola `Failed!` / `Success!` lalu penjelasan bahasa Indonesia.

## Aturan email kampus
- Hanya email berformat `<NIM 12 digit>@mhs.uin-antasari.ac.id` yang bisa Sign Up dan Login (menjadi Reader atau Uploader). Contoh dummy: `123456789012@mhs.uin-antasari.ac.id`.
- Email dengan format lain tidak bisa membuat akun. Pemiliknya cukup memakai web sebagai **Guest** (hanya membaca dan Search).

## 0. Akses sebagai Guest

```mermaid
sequenceDiagram
    actor G as Guest
    participant UI as Antarmuka Quincy
    participant S as Server Quincy

    G->>UI: Buka web Quincy
    UI->>S: Minta beranda
    S-->>UI: Data beranda
    UI-->>G: Tampilkan beranda sebagai Guest, dengan tombol Login dan Sign Up
    Note over G,S: Guest boleh membaca, melihat karya, dan Search. Aksi yang butuh login (Upload, Like, Comment, Report) mengarahkan ke halaman Login.
```

## 1. Sign Up

```mermaid
sequenceDiagram
    actor G as Guest
    participant UI as Antarmuka Quincy
    participant S as Server Quincy
    participant DB as Basis Data

    G->>UI: Pilih Sign Up
    UI-->>G: Tampilkan formulir Sign Up
    G->>UI: Isi username, email kampus, password lalu kirim
    UI->>S: Kirim data pendaftaran
    S->>S: Validasi isian, username, password, dan format email kampus mahasiswa

    break Isian tidak valid atau email bukan email kampus mahasiswa
        S-->>UI: Kirim rincian kesalahan
        UI-->>G: Pertahankan isian kecuali password, tampilkan kesalahan validasi dalam bahasa Indonesia
    end

    S->>DB: Cek username dan email kampus sudah dipakai atau belum
    DB-->>S: Hasil pengecekan

    break Username atau email kampus sudah terdaftar
        S-->>UI: Kirim status duplikat
        UI-->>G: Tampilkan kesalahan, tetap di halaman Sign Up
    end

    S->>S: Hash password
    S->>DB: Simpan pengguna baru dengan peran Reader
    DB-->>S: Hasil penyimpanan

    break Penyimpanan gagal
        S-->>UI: Kirim status gagal
        UI-->>G: Tampilkan Failed! dan penjelasan, pertahankan isian, tawarkan Retry
    end

    S-->>UI: Pendaftaran berhasil
    UI-->>G: Tampilkan Success! dan penjelasan, lalu arahkan ke halaman Login
```

## 2. Login

```mermaid
sequenceDiagram
    actor G as Guest
    participant UI as Antarmuka Quincy
    participant S as Server Quincy
    participant DB as Basis Data

    G->>UI: Pilih Login
    UI-->>G: Tampilkan formulir Login
    G->>UI: Isi email kampus dan password lalu kirim
    UI->>S: Kirim kredensial
    S->>DB: Ambil pengguna berdasarkan email kampus
    DB-->>S: Data pengguna atau tidak ditemukan
    S->>S: Cocokkan password dengan password hash

    break Pengguna tidak ditemukan atau password salah
        S-->>UI: Kirim status gagal
        UI-->>G: Tampilkan Failed! dan penjelasan, tetap di halaman Login
    end

    S->>S: Buat sesi login sesuai peran akun (Reader, Uploader, atau Admin)
    S-->>UI: Berhasil dan tujuan setelah login
    UI-->>G: Arahkan ke tujuan semula (misalnya formulir Upload), atau ke beranda

    Note over G,DB: Akun Admin dibuat manual oleh pemilik proyek dan masuk lewat formulir yang sama
```

## 3. Log Out

```mermaid
sequenceDiagram
    actor P as Pengguna
    participant UI as Antarmuka Quincy
    participant S as Server Quincy

    P->>UI: Pilih Log Out
    UI-->>P: Tampilkan dialog konfirmasi Log Out
    P->>UI: Pilih Confirm
    UI->>S: Minta akhiri sesi
    S->>S: Hapus sesi login
    S-->>UI: Sesi berakhir
    UI-->>P: Arahkan ke beranda sebagai Guest
```

## Aturan
- Sign Up memakai email kampus mahasiswa. Setiap akun baru berperan **Reader**.
- Setelah Sign Up berhasil, pengguna diarahkan ke halaman Login (tidak otomatis login), sesuai alur activity diagram.
- Password disimpan sebagai hash, tidak pernah polos.
- Pesan gagal Login tidak membedakan "email tidak ditemukan" dan "password salah". Email non-kampus tidak punya akun, jadi Login-nya selalu gagal.
- Tidak ada Login dengan Google.

## ASUMSI (belum dikonfirmasi pemilik, ubah kalau salah)
1. "Verifikasi email kampus" = **cek format email** saat Sign Up (keputusan pemilik). Cek format **tidak membuktikan** email itu milik si pendaftar: siapa pun yang tahu NIM orang lain bisa mendaftar dengan email itu. Verifikasi lewat link konfirmasi (perlu kirim email) belum ada di MVP.
2. NIM selalu tepat 12 digit (mengikuti contoh format dari pemilik). Kalau ada NIM dengan jumlah digit lain, aturan di `business-rules.md` perlu diubah.
3. Login memakai **email kampus + password**.
4. Setelah Sign Up, pengguna login manual (tidak auto-login).
5. Halaman pertama saat web dibuka adalah Beranda sebagai Guest (tanpa login wall).
6. Log Out meminta konfirmasi lewat dialog (mengikuti dialog konfirmasi di wireflow referensi).

---

**Terkait:** [use-case](use-case.md) · [routes](routes.md) · [business-rules](business-rules.md) · [sequence-upload](sequence-upload.md)
