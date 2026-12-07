import enum
import uuid
from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from sqlalchemy.engine import Engine

db = SQLAlchemy()


@event.listens_for(Engine, "connect")
def enable_sqlite_foreign_keys(dbapi_connection, connection_record):
    # SQLite mematikan foreign key secara default, padahal Delete berantai butuh ini.
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def new_id():
    return str(uuid.uuid4())


def utc_now():
    return datetime.now(timezone.utc)


class UserRole(enum.Enum):
    READER = "READER"
    UPLOADER = "UPLOADER"
    ADMIN = "ADMIN"


class ReportStatus(enum.Enum):
    OPEN = "OPEN"
    RESOLVED = "RESOLVED"


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.String(36), primary_key=True, default=new_id)
    # NOCASE: "Budi" dan "budi" dianggap username yang sama.
    username = db.Column(db.String(300, collation="NOCASE"), unique=True, nullable=False)
    campus_email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum(UserRole), nullable=False, default=UserRole.READER)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    # Foto profil hasil crop (persegi, dibulatkan lewat CSS). Kosong = tampil ikon orang.
    avatar_url = db.Column(db.String(255))
    # Terakhir membuka halaman web saat login (untuk daftar user di halaman Admin). Kosong = belum pernah.
    last_active_at = db.Column(db.DateTime)

    works =db.relationship("Work", back_populates="owner")


class Work(db.Model):
    """Induk abstract. Komik dan ilustrasi disimpan di satu tabel `works`, dibedakan kolom `type`."""

    __tablename__ = "works"

    id = db.Column(db.String(36), primary_key=True, default=new_id)
    type = db.Column(db.String(20), nullable=False)
    owner_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=False, index=True)
    title = db.Column(db.String(100), nullable=False, index=True)
    description = db.Column(db.String(1000), nullable=False, default="")
    published_at = db.Column(db.DateTime, nullable=False, default=utc_now, index=True)
    # Sampul komik dan novel. Ditaruh di induk karena dipakai dua jenis karya; untuk ilustrasi selalu NULL.
    cover_url = db.Column(db.String(255))

    owner = db.relationship("User", back_populates="works")
    # Hanya Comic dan Novel yang punya bab; untuk Illustration daftarnya selalu kosong.
    chapters = db.relationship(
        "Chapter",
        back_populates="work",
        cascade="all, delete-orphan",
        order_by="Chapter.chapter_number",
    )
    comments = db.relationship("Comment", back_populates="work", cascade="all, delete-orphan")
    likes = db.relationship("Like", back_populates="work", cascade="all, delete-orphan")
    reports = db.relationship("Report", back_populates="work", cascade="all, delete-orphan")

    __mapper_args__ = {"polymorphic_on": "type", "polymorphic_abstract": True}


class Comic(Work):
    __mapper_args__ = {"polymorphic_identity": "comic"}


class Novel(Work):
    __mapper_args__ = {"polymorphic_identity": "novel"}


class Illustration(Work):
    image = db.relationship(
        "IllustrationImage",
        back_populates="illustration",
        cascade="all, delete-orphan",
        uselist=False,  # tepat satu gambar, jadi bukan list
    )

    __mapper_args__ = {"polymorphic_identity": "illustration"}


class Chapter(db.Model):
    """Bab komik (berisi gambar) atau bab novel (berisi teks di kolom content)."""

    __tablename__ = "chapters"

    id = db.Column(db.String(36), primary_key=True, default=new_id)
    # Nama kolom di database tetap "comic_id" (nama lama sebelum ada novel), supaya database yang sudah
    # berjalan tidak perlu diubah. Di kode dipanggil work_id karena bisa milik komik atau novel.
    work_id = db.Column(
        "comic_id", db.String(36), db.ForeignKey("works.id", ondelete="CASCADE"), nullable=False
    )
    chapter_number = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(100), nullable=False)
    published_at = db.Column(db.DateTime, nullable=False, default=utc_now, index=True)
    content = db.Column(db.Text)  # isi bab novel; kosong untuk bab komik

    __table_args__ = (db.UniqueConstraint(work_id, chapter_number),)

    work = db.relationship("Work", back_populates="chapters")
    images = db.relationship(
        "ComicImage",
        back_populates="chapter",
        cascade="all, delete-orphan",
        order_by="ComicImage.position",
    )
    comments = db.relationship("Comment", back_populates="chapter", cascade="all, delete-orphan")
    reports = db.relationship("Report", back_populates="chapter", cascade="all, delete-orphan")


class ComicImage(db.Model):
    __tablename__ = "comic_images"
    __table_args__ = (db.UniqueConstraint("chapter_id", "position"),)

    id = db.Column(db.String(36), primary_key=True, default=new_id)
    chapter_id = db.Column(
        db.String(36), db.ForeignKey("chapters.id", ondelete="CASCADE"), nullable=False
    )
    file_url = db.Column(db.String(255), nullable=False)
    position = db.Column(db.Integer, nullable=False)  # urutan baca, mulai dari 1

    chapter = db.relationship("Chapter", back_populates="images")


class IllustrationImage(db.Model):
    __tablename__ = "illustration_images"

    id = db.Column(db.String(36), primary_key=True, default=new_id)
    illustration_id = db.Column(
        db.String(36),
        db.ForeignKey("works.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    file_url = db.Column(db.String(255), nullable=False)

    illustration = db.relationship("Illustration", back_populates="image")


class Comment(db.Model):
    __tablename__ = "comments"
    __table_args__ = (
        db.Index("ix_comments_work_created", "work_id", "created_at"),
        db.Index("ix_comments_chapter_created", "chapter_id", "created_at"),
        db.Index("ix_comments_parent", "parent_id"),
    )

    id = db.Column(db.String(36), primary_key=True, default=new_id)
    work_id = db.Column(db.String(36), db.ForeignKey("works.id", ondelete="CASCADE"), nullable=False)
    # Kosong = Comment untuk karya, terisi = Comment untuk bab itu (work_id tetap diisi komiknya).
    chapter_id = db.Column(db.String(36), db.ForeignKey("chapters.id", ondelete="CASCADE"))
    # Kosong = komen utama, terisi = balasan untuk komen utama itu. Balasan hanya satu tingkat:
    # membalas sebuah balasan tetap menunjuk ke komen utamanya (business-rules.md bagian 5).
    parent_id = db.Column(db.String(36), db.ForeignKey("comments.id", ondelete="CASCADE"))
    user_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=False)
    content = db.Column(db.String(500), nullable=False)
    # True = komen utama yang dihapus padahal punya balasan: tampil "Comment ini sudah dihapus", balasannya tetap ada.
    is_deleted = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    work = db.relationship("Work", back_populates="comments")
    chapter = db.relationship("Chapter", back_populates="comments")
    user = db.relationship("User")
    parent = db.relationship("Comment", remote_side="Comment.id", back_populates="replies")
    # Balasan terlama di atas, seperti percakapan. cascade: Delete karya menghapus balasan sebelum komen utamanya.
    replies = db.relationship(
        "Comment", back_populates="parent", cascade="all, delete-orphan", order_by="Comment.created_at"
    )


class Like(db.Model):
    __tablename__ = "likes"
    # Satu pengguna hanya boleh satu Like per karya.
    __table_args__ = (db.UniqueConstraint("work_id", "user_id"),)

    id = db.Column(db.String(36), primary_key=True, default=new_id)
    work_id = db.Column(db.String(36), db.ForeignKey("works.id", ondelete="CASCADE"), nullable=False)
    user_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    work = db.relationship("Work", back_populates="likes")


class Report(db.Model):
    __tablename__ = "reports"
    __table_args__ = (db.Index("ix_reports_status_created", "status", "created_at"),)

    id = db.Column(db.String(36), primary_key=True, default=new_id)
    work_id = db.Column(db.String(36), db.ForeignKey("works.id", ondelete="CASCADE"), nullable=False)
    # Kosong = Report untuk karya, terisi = Report untuk bab itu (work_id tetap diisi komiknya).
    chapter_id = db.Column(db.String(36), db.ForeignKey("chapters.id", ondelete="CASCADE"))
    reporter_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=False)
    reason = db.Column(db.String(500), nullable=False)
    status = db.Column(db.Enum(ReportStatus), nullable=False, default=ReportStatus.OPEN)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    work = db.relationship("Work", back_populates="reports")
    chapter = db.relationship("Chapter", back_populates="reports")
    reporter = db.relationship("User")


class Notification(db.Model):
    """Notifikasi untuk pemilik karya: ada orang yang Like atau Comment di karyanya.

    Semua foreign key memakai ON DELETE CASCADE, jadi notifikasi ikut hilang kalau Like-nya dibatalkan (Unlike),
    Comment-nya dihapus, karyanya dihapus, atau akunnya dihapus. Database yang menghapus, bukan kode Python.
    """

    __tablename__ = "notifications"
    __table_args__ = (db.Index("ix_notifications_recipient_created", "recipient_id", "created_at"),)

    id = db.Column(db.String(36), primary_key=True, default=new_id)
    recipient_id = db.Column(db.String(36), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    actor_id = db.Column(db.String(36), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    work_id = db.Column(db.String(36), db.ForeignKey("works.id", ondelete="CASCADE"), nullable=False)
    # Salah satu terisi: like_id (notifikasi Like) atau comment_id (notifikasi Comment).
    like_id = db.Column(db.String(36), db.ForeignKey("likes.id", ondelete="CASCADE"))
    comment_id = db.Column(db.String(36), db.ForeignKey("comments.id", ondelete="CASCADE"))
    is_read = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    recipient = db.relationship("User", foreign_keys=[recipient_id])
    actor = db.relationship("User", foreign_keys=[actor_id])
    work = db.relationship("Work")
    like = db.relationship("Like")
    comment = db.relationship("Comment")


class Bookmark(db.Model):
    """Karya atau bab yang disimpan user. chapter_id kosong = bookmark seluruh karya."""

    __tablename__ = "bookmarks"
    __table_args__ = (db.Index("ix_bookmarks_user_created", "user_id", "created_at"),)

    id = db.Column(db.String(36), primary_key=True, default=new_id)
    user_id = db.Column(db.String(36), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    work_id = db.Column(db.String(36), db.ForeignKey("works.id", ondelete="CASCADE"), nullable=False)
    chapter_id = db.Column(db.String(36), db.ForeignKey("chapters.id", ondelete="CASCADE"))
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    work = db.relationship("Work")
    chapter = db.relationship("Chapter")


class ReadingHistory(db.Model):
    """Bab komik/novel yang pernah dibuka user login. Satu baris per bab; dibuka lagi = waktunya diperbarui."""

    __tablename__ = "reading_history"
    __table_args__ = (
        db.UniqueConstraint("user_id", "chapter_id"),
        db.Index("ix_reading_history_user_read", "user_id", "read_at"),
    )

    id = db.Column(db.String(36), primary_key=True, default=new_id)
    user_id = db.Column(db.String(36), db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    chapter_id = db.Column(db.String(36), db.ForeignKey("chapters.id", ondelete="CASCADE"), nullable=False)
    read_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    chapter = db.relationship("Chapter")
