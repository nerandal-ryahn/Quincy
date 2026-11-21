from flask import Blueprint, render_template

from app.accounts import role_required
from app.models import UserRole

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    return render_template("index.html")


# Sementara: halaman ini diganti form Upload asli di Blok 3.
@bp.route("/upload")
@role_required(UserRole.READER, UserRole.UPLOADER)
def upload():
    return render_template("upload_placeholder.html")
