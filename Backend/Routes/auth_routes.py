# backend/routes/auth_routes.py

from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from flask_mail import Message
from extensions import db, mail
from models.user import User
import secrets

auth_routes = Blueprint("auth_routes", __name__)

reset_tokens = {}

# ==========================
# SIGNUP
# ==========================
@auth_routes.route("/signup", methods=["POST"])
def signup():
    data = request.json

    username = data.get("username", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not username or not email or not password:
        return jsonify({"error": "All fields are required"}), 400

    # ✅ Institution restriction
    if "MLRIT" not in username.upper():
        return jsonify({"error": "Username must contain 'MLRIT'"}), 400

    if not email.endswith("@mlrit.ac.in"):
        return jsonify({"error": "Email must be official MLRIT email"}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"error": "Username already exists"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already registered"}), 400

    user = User(username=username, email=email)
    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "Registration successful"}), 201


# ==========================
# LOGIN
# ==========================
@auth_routes.route("/login", methods=["POST"])
def login():
    data = request.json

    username = data.get("username")
    password = data.get("password")

    user = User.query.filter_by(username=username).first()

    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid credentials"}), 401

    token = create_access_token(
        identity=user.id,
        additional_claims={"role": user.role}
    )

    return jsonify({
    "access_token": token,
    "role": user.role,
    "username": user.username   # 👈 ADD THIS
    })


# ==========================
# FORGOT PASSWORD
# ==========================
@auth_routes.route("/forgot-password", methods=["POST"])
def forgot_password():
    email = request.json.get("email")

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"error": "Email not found"}), 404

    token = secrets.token_urlsafe(32)
    reset_tokens[token] = user.id

    msg = Message(
        subject="Password Reset",
        recipients=[email],
        body=f"Your password reset token: {token}"
    )
    mail.send(msg)

    return jsonify({"message": "Reset email sent"})


# ==========================
# RESET PASSWORD
# ==========================
@auth_routes.route("/reset-password", methods=["POST"])
def reset_password():
    token = request.json.get("token")
    new_password = request.json.get("password")

    user_id = reset_tokens.get(token)

    if not user_id:
        return jsonify({"error": "Invalid or expired token"}), 400

    user = User.query.get(user_id)
    user.set_password(new_password)
    db.session.commit()

    del reset_tokens[token]

    return jsonify({"message": "Password updated"})