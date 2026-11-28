import os
from flask import Blueprint, send_from_directory, current_app, abort

uploads_bp = Blueprint("uploads", __name__)

@uploads_bp.route("/<path:filename>")
def serve_upload(filename):
    upload_folder = current_app.config["UPLOAD_FOLDER"]
    return send_from_directory(upload_folder, filename)
