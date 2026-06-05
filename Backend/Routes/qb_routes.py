import os
from flask import Blueprint, request, jsonify

qb_routes = Blueprint("qb_routes", __name__)

BASE_DIR = os.path.dirname(__file__)
UPLOAD_FOLDER = os.path.join(BASE_DIR, "../static/uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {"xlsx", "xls"}

@qb_routes.route("/upload/qb", methods=["POST"])
def upload_question_bank():
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return jsonify({"error": "Only Excel files allowed"}), 400

    qb_path = os.path.join(UPLOAD_FOLDER, "current_qb.xlsx")

    # remove old QB files
    for f in os.listdir(UPLOAD_FOLDER):
        if f.lower().endswith((".xlsx", ".xls")) and "template" not in f.lower():
            os.remove(os.path.join(UPLOAD_FOLDER, f))

    file.save(qb_path)

    return jsonify({"message": "Question Bank uploaded"}), 200