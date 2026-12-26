import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

load_dotenv()

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)

    db_host = os.getenv("DB_HOST")
    if db_host:
        db_user = os.getenv("DB_USER", "postgres")
        db_pass = os.getenv("DB_PASS", "")
        db_port = os.getenv("DB_PORT", "5432")
        db_name = os.getenv("DB_NAME", "postgres")
        db_uri = (
            f"postgresql+psycopg://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
            f"?sslmode=verify-full&sslrootcert=/app/global-bundle.pem"
        )
    else:
        db_uri = "sqlite:///local_orders.db"

    app.config["SQLALCHEMY_DATABASE_URI"] = db_uri
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    from .main import bp
    app.register_blueprint(bp)

    return app
