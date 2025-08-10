from flask import Flask, render_template, jsonify
from .extensions import db, migrate
from .routes import main_bp, api_bp
import os

def create_app(test_config: dict | None = None):
    app = Flask(__name__)

    # Core configuration
    app.config.setdefault("SQLALCHEMY_DATABASE_URI", os.getenv("DATABASE_URL", "sqlite:///donations.db"))
    app.config.setdefault("SQLALCHEMY_TRACK_MODIFICATIONS", False)
    # SECRET_KEY may exist with value None; ensure it's a non-empty string
    if not app.config.get("SECRET_KEY"):
        app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-key")
    app.config.setdefault("PAGINATION_PAGE_SIZE", 10)

    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    # Basic error handlers (HTML + JSON negotiation simplified)
    @app.errorhandler(404)
    def not_found(e):
        if _wants_json():
            return jsonify({"error": "Not found"}), 404
        return render_template('base.html', content="<div class='container mt-4'><h3>404 Not Found</h3></div>"), 404

    @app.errorhandler(500)
    def server_error(e):
        if _wants_json():
            return jsonify({"error": "Internal server error"}), 500
        return render_template('base.html', content="<div class='container mt-4'><h3>Server Error</h3></div>"), 500

    def _wants_json():
        from flask import request
        best = request.accept_mimetypes.best_match(['application/json', 'text/html'])
        return best == 'application/json' and request.accept_mimetypes[best] > request.accept_mimetypes['text/html']

    @app.shell_context_processor
    def shell_ctx():
        from .models import Donation
        return {"db": db, "Donation": Donation}

    return app
