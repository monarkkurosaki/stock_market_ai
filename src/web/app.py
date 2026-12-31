"""Flask application factory."""

from flask import Flask

from .routes import api_bp


def create_app() -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(__name__)
    app.json.sort_keys = False
    app.register_blueprint(api_bp)
    return app
