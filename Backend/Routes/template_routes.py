# backend/routes/template_routes.py

from flask import Blueprint, request, jsonify
import os

template_routes = Blueprint("template_routes", __name__)

BASE_DIR = os.path.dirname(__file__)
UPLOAD_FOLDER = os.path.join(BASE_DIR, "../static/uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {"xlsx", "xls"}

@template_routes.route("/upload/template", methods=["POST"])
def upload_template():
    if "file" not in request.files:
        return jsonify({"error": "No file part in request"}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400

    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return jsonify({"error": "Only Excel template files are allowed"}), 400

    template_path = os.path.join(UPLOAD_FOLDER, "current_template.xlsx")

    # Remove old template files
    for f in os.listdir(UPLOAD_FOLDER):
        if f.lower().endswith((".xlsx", ".xls")) and "template" in f.lower():
            os.remove(os.path.join(UPLOAD_FOLDER, f))

    file.save(template_path)

    return jsonify({
        "message": "Template uploaded successfully"
    }), 200