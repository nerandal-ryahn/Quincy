from flask import Blueprint, render_template, request

from app.models import Chapter, Comic, Illustration, Novel, Work

bp = Blueprint("main", __name__)

ITEMS_PER_SECTION = 6  # business-rules.md bagian 8
SEARCH_PER_PAGE = 12  # business-rules.md bagian 7
MAX_KEYWORD_LENGTH = 100
# Nilai ?type= yang dikenal. Work = semua jenis sekaligus.
WORK_TYPES = {"all": Work, "comic": Comic, "novel": Novel, "illustration": Illustration}


@bp.route("/")
def index():
    latest_comics = Comic.query.order_by(Comic.published_at.desc()).limit(ITEMS_PER_SECTION).all()
    # "Bab Baru" khusus bab komik; bab novel tampil di bawah kartu Novel Terbaru.
    latest_chapters = (
        Chapter.query.join(Chapter.work).filter(Work.type == "comic")
        .order_by(Chapter.published_at.desc()).limit(ITEMS_PER_SECTION).all()
    )
    latest_illustrations = (
        Illustration.query.order_by(Illustration.published_at.desc()).limit(ITEMS_PER_SECTION).all()
    )
    latest_novels = Novel.query.order_by(Novel.published_at.desc()).limit(ITEMS_PER_SECTION).all()
    return render_template(
        "index.html",
        latest_comics=latest_comics,
        latest_chapters=latest_chapters,
        latest_illustrations=latest_illustrations,
        latest_novels=latest_novels,
    )


@bp.route("/search")
def search():
    keyword = request.args.get("q", "").strip()[:MAX_KEYWORD_LENGTH]
    work_type = request.args.get("type", "all")
    if work_type not in WORK_TYPES:
        work_type = "all"  # nilai aneh di URL dianggap "Semua", bukan error
    page = request.args.get("page", 1, type=int)  # bukan angka -> halaman 1

    model = WORK_TYPES[work_type]
    query = model.query
    if keyword:
        # autoescape: % dan _ dari user dicari sebagai teks biasa, bukan wildcard LIKE.
        query = query.filter(model.title.icontains(keyword, autoescape=True))
    # error_out=False: halaman di luar jangkauan jadi daftar kosong, bukan 404.
    results = query.order_by(model.published_at.desc()).paginate(
        page=page, per_page=SEARCH_PER_PAGE, error_out=False
    )
    return render_template("search.html", keyword=keyword, work_type=work_type, results=results)
