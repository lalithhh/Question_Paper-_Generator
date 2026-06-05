# backend/app.py

from dotenv import load_dotenv
load_dotenv()

import logging
from flask import Flask
from flask_cors import CORS
from extensions import db, mail, jwt

from routes.auth_routes import auth_routes
from routes.dashboard_routes import dashboard_routes
from routes.qb_routes import qb_routes
from routes.template_routes import template_routes
from routes.paper_routes import paper_routes

from models.user import User


# ==========================
# LOGGING CONFIGURATION
# ==========================
def configure_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[
            logging.StreamHandler(),                # Console logs
            logging.FileHandler("backend.log")      # File logs
        ],
    )


def create_app():
    configure_logging()
    logger = logging.getLogger(__name__)

    app = Flask(__name__)

    logger.info("Starting QP Generator backend...")

    # ==========================
    # ENABLE CORS
    # ==========================
    CORS(app)
    logger.info("CORS enabled")

    # ==========================
    # DATABASE CONFIG
    # ==========================
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///mlrit_users.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    logger.info("Database configured")

    # ==========================
    # JWT CONFIG
    # ==========================
    app.config["JWT_SECRET_KEY"] = "super-secret-key"
    #logger.info("JWT configured")

    # ==========================
    # MAIL CONFIG
    # ==========================
    app.config["MAIL_SERVER"] = "smtp.gmail.com"
    app.config["MAIL_PORT"] = 587
    app.config["MAIL_USE_TLS"] = True
    app.config["MAIL_USERNAME"] = "your_email@gmail.com"
    app.config["MAIL_PASSWORD"] = "your_app_password"
    logger.info("Mail service configured")

    # ==========================
    # INIT EXTENSIONS
    # ==========================
    db.init_app(app)
    mail.init_app(app)
    jwt.init_app(app)
    logger.info("Extensions initialized")

    # ==========================
    # REGISTER BLUEPRINTS
    # ==========================
    app.register_blueprint(auth_routes, url_prefix="/auth")
    app.register_blueprint(dashboard_routes, url_prefix="/dashboard")
    app.register_blueprint(qb_routes, url_prefix="/qb")
    app.register_blueprint(template_routes, url_prefix="/template")
    app.register_blueprint(paper_routes, url_prefix="/paper")
    logger.info("Blueprints registered")

    # ==========================
    # CREATE TABLES
    # ==========================
    with app.app_context():
        db.create_all()
        logger.info("Database tables created / verified")

    logger.info("Backend initialization complete")

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)