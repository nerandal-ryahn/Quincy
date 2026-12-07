import io
from datetime import timedelta

import click
from PIL import Image, ImageDraw, ImageFont
from werkzeug.datastructures import FileStorage
from werkzeug.security import generate_password_hash

from app.accounts import normalize_username, validate_account
from app.models import (
    Chapter, Comic, ComicImage, Comment, Illustration, IllustrationImage, Like, Report, User, UserRole, Work,
    db, utc_now,
)
from app.uploads import delete_files, save_image


@click.command("create-admin")
@click.option("--username", prompt="Username")
@click.option("--email", prompt="Email kampus")
@click.password_option(prompt="Password", confirmation_prompt="Ulangi password")
def create_admin(username, email, password):
    """Buat akun Admin (Admin tidak bisa dibuat lewat Sign Up)."""
    username = normalize_username(username)
    email = email.strip().lower()

    # Aturannya sama persis dengan Sign Up.
    errors = validate_account(username, email, password)
    if errors:
        raise click.ClickException(" ".join(errors.values()))

    admin = User(
        username=username,
        campus_email=email,
        password_hash=generate_password_hash(password),
        role=UserRole.ADMIN,
    )
    db.session.add(admin)
    db.session.commit()
    click.echo(f"Akun Admin '{username}' berhasil dibuat.")


# ---------- Data contoh untuk demo ----------
# NIM sengaja palsu (000000000001 dst), jangan diganti NIM asli.
DEMO_USERS = {
    "nara demo": "000000000001",  # Uploader: punya komik dan ilustrasi
    "rani demo": "000000000002",  # Uploader
    "budi demo": "000000000003",  # Reader: belum pernah Upload
}
# (pemilik, judul, deskripsi, warna sampul, daftar judul bab)
DEMO_COMICS = [
    ("nara demo", "Langit Senja", "Kisah dua sahabat yang menemukan dunia baru di balik kota mereka.",
     "#2f6f73", ["Awal Perjalanan", "Pertemuan Baru"]),
    ("nara demo", "Kota Hujan", "Hujan tidak pernah berhenti di kota kecil ini. Kenapa?",
     "#3b4f7a", ["Payung Merah"]),
    ("rani demo", "Ruang Mimpi", "Setiap malam, Dimas terbangun di ruangan yang sama.",
     "#6b3f6e", ["Pintu Pertama", "Lorong Biru"]),
]
# (pemilik, judul, deskripsi, warna)
DEMO_ILLUSTRATIONS = [
    ("nara demo", "Sudut Kota", "Sketsa sore hari di dekat kampus.", "#8a5a2b"),
    ("rani demo", "Taman Sunyi", "", "#2e6b45"),
    ("rani demo", "Cahaya Pagi", "Latihan pewarnaan digital.", "#9a7b2f"),
]
PAGES_PER_CHAPTER = 3


def make_demo_image(text, color, size, folder):
    """Gambar warna polos bertuliskan teks, disimpan lewat save_image yang sama dengan Upload."""
    image = Image.new("RGB", size, color)
    font = ImageFont.load_default(size=size[0] // 14)
    center = (size[0] // 2, size[1] // 2)
    ImageDraw.Draw(image).multiline_text(center, text, fill="white", font=font, anchor="mm", align="center")
    buffer = io.BytesIO()
    image.save(buffer, "PNG")
    buffer.seek(0)
    return save_image(FileStorage(buffer, filename="demo.png"), folder)


@click.command("seed-demo")
@click.password_option(prompt="Password untuk semua akun demo", confirmation_prompt="Ulangi password")
def seed_demo(password):
    """Isi data contoh untuk demo: 3 akun dummy, komik, ilustrasi, Like, Comment, dan 1 laporan."""
    if not 8 <= len(password) <= 128:
        raise click.ClickException("Password harus 8-128 karakter.")
    emails = [f"{nim}@mhs.uin-antasari.ac.id" for nim in DEMO_USERS.values()]
    if User.query.filter(User.campus_email.in_(emails)).first():
        raise click.ClickException("Data demo sudah ada. Perintah ini hanya boleh dijalankan sekali.")

    saved_files = []
    try:
        password_hash = generate_password_hash(password)
        users = {}
        for username, nim in DEMO_USERS.items():
            role = UserRole.READER if username == "budi demo" else UserRole.UPLOADER
            users[username] = User(username=username, campus_email=f"{nim}@mhs.uin-antasari.ac.id",
                                   password_hash=password_hash, role=role)
            db.session.add(users[username])

        # Waktu terbit dibuat mundur beberapa jam supaya urutan "terbaru dulu" terlihat wajar.
        hours_ago = 0
        works = {}
        for owner, title, description, color, chapter_titles in DEMO_COMICS:
            cover_url = make_demo_image(title, color, (600, 800), "covers")
            saved_files.append(cover_url)
            comic = Comic(owner=users[owner], title=title, description=description, cover_url=cover_url,
                          published_at=utc_now() - timedelta(hours=hours_ago))
            for number, chapter_title in enumerate(chapter_titles, start=1):
                chapter = Chapter(work=comic, chapter_number=number, title=chapter_title,
                                  published_at=utc_now() - timedelta(hours=hours_ago))
                for position in range(1, PAGES_PER_CHAPTER + 1):
                    text = f"{title}\nBab {number} · halaman {position}/{PAGES_PER_CHAPTER}"
                    file_url = make_demo_image(text, color, (800, 1200), "chapters")
                    saved_files.append(file_url)
                    chapter.images.append(ComicImage(file_url=file_url, position=position))
                hours_ago += 1
            works[title] = comic
            hours_ago += 2

        for owner, title, description, color in DEMO_ILLUSTRATIONS:
            file_url = make_demo_image(title, color, (800, 1000), "illustrations")
            saved_files.append(file_url)
            illustration = Illustration(owner=users[owner], title=title, description=description,
                                        published_at=utc_now() - timedelta(hours=hours_ago))
            illustration.image = IllustrationImage(file_url=file_url)
            works[title] = illustration
            hours_ago += 3

        db.session.add_all(works.values())
        db.session.flush()  # id user baru terisi saat flush; Like hanya punya kolom user_id

        for username, title in [("budi demo", "Langit Senja"), ("rani demo", "Langit Senja"),
                                ("budi demo", "Sudut Kota"), ("nara demo", "Ruang Mimpi")]:
            db.session.add(Like(work=works[title], user_id=users[username].id))
        for username, title, content in [
            ("budi demo", "Langit Senja", "Cerita pembukanya menarik! Jadi penasaran dengan bab selanjutnya."),
            ("rani demo", "Langit Senja", "Suka banget sama suasana kotanya."),
            ("budi demo", "Taman Sunyi", "Warnanya adem, cocok jadi wallpaper."),
        ]:
            db.session.add(Comment(work=works[title], user=users[username], content=content))
        db.session.add(Report(work=works["Kota Hujan"], reporter=users["budi demo"],
                              reason="Contoh laporan untuk mencoba halaman Laporan Admin."))
        db.session.commit()
    except Exception:
        # Jangan tinggalkan data setengah jadi atau file yatim.
        db.session.rollback()
        delete_files(saved_files)
        raise

    click.echo(f"Data demo dibuat: {len(DEMO_USERS)} akun, {len(DEMO_COMICS)} komik, "
               f"{len(DEMO_ILLUSTRATIONS)} ilustrasi.")
    for username, nim in DEMO_USERS.items():
        click.echo(f"  {username}: {nim}@mhs.uin-antasari.ac.id")


@click.command("unseed-demo")
@click.confirmation_option(prompt="Hapus semua akun demo beserta karya, Comment, Like, dan laporan mereka? "
                                  "Tidak bisa dibatalkan.")
def unseed_demo():
    """Hapus data dari seed-demo. Akun Admin dan akun asli tidak disentuh."""
    # Diimpor di dalam fungsi supaya tidak ada import melingkar saat aplikasi dimuat.
    from app.routes.edit import get_work_files

    emails = [f"{nim}@mhs.uin-antasari.ac.id" for nim in DEMO_USERS.values()]
    demo_users = User.query.filter(User.campus_email.in_(emails)).all()
    if not demo_users:
        click.echo("Tidak ada data demo untuk dihapus.")
        return

    demo_ids = [user.id for user in demo_users]
    works = Work.query.filter(Work.owner_id.in_(demo_ids)).all()
    # File dikumpulkan dulu, sebelum datanya hilang dari database.
    files = [user.avatar_url for user in demo_users if user.avatar_url]
    for work in works:
        files.extend(get_work_files(work))

    # Cascade di models.py menghapus bab, Comment, Like, dan Report yang menempel pada karya demo.
    for work in works:
        db.session.delete(work)
    db.session.flush()
    # Sisa Comment, Like, dan Report yang dibuat akun demo di karya milik orang lain.
    Comment.query.filter(Comment.user_id.in_(demo_ids)).delete(synchronize_session=False)
    Like.query.filter(Like.user_id.in_(demo_ids)).delete(synchronize_session=False)
    Report.query.filter(Report.reporter_id.in_(demo_ids)).delete(synchronize_session=False)
    for user in demo_users:
        db.session.delete(user)
    db.session.commit()

    # Database dulu, baru file, sama seperti hapus karya biasa.
    delete_files(files)
    click.echo(f"Data demo dihapus: {len(demo_users)} akun, {len(works)} karya.")
