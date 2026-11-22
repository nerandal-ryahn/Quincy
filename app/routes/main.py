from flask import Blueprint, render_template

from app.models import Chapter, Comic, Illustration

bp = Blueprint("main", __name__)

ITEMS_PER_SECTION = 6  # business-rules.md bagian 8


@bp.route("/")
def index():
    latest_comics = Comic.query.order_by(Comic.published_at.desc()).limit(ITEMS_PER_SECTION).all()
    latest_chapters = Chapter.query.order_by(Chapter.published_at.desc()).limit(ITEMS_PER_SECTION).all()
    latest_illustrations = (
        Illustration.query.order_by(Illustration.published_at.desc()).limit(ITEMS_PER_SECTION).all()
    )
    return render_template(
        "index.html",
        latest_comics=latest_comics,
        latest_chapters=latest_chapters,
        latest_illustrations=latest_illustrations,
    )
