from flask import Flask
from app.models import db
from app.routes import api_bp


def create_app(config_object=None):
    app = Flask(__name__)
    app.config.from_object(config_object or "app.config.Config")

    db.init_app(app)
    app.register_blueprint(api_bp)

    return app