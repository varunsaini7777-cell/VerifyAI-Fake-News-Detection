"""
Flask application factory.
Serves only as REST API — React frontend is separate (Vite dev server / build).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, jsonify
from flask_cors import CORS
from config.settings import config
from config.logging import setup_logging
from backend.database import db
from backend.models import QueryRecord, ReportRecord
from backend.api.routes import register_routes
from backend.api.errors import register_error_handlers
from backend.api.v2.routes_predict import predict_bp as predict_v2_bp

setup_logging(config.LOG_LEVEL, config.LOG_FILE)


def create_app(config_obj=None):
    """Flask application factory."""
    app = Flask(__name__)

    cfg = config_obj or config
    app.config.from_object(cfg)

    # Allow React dev server (Vite :5173) and production build
    CORS(app, origins=[
        "http://localhost:5173",   # Vite dev
        "http://localhost:3000",   # CRA dev (backup)
        "http://127.0.0.1:5173",
    ])

    # Database
    db.init_app(app)
    with app.app_context():
        db.create_all()

    # Error handlers
    register_error_handlers(app)

    # API v1 routes (backward compat — all under /api/*)
    register_routes(app)

    # API v2 routes (new pipeline — /api/v2/*)
    app.register_blueprint(predict_v2_bp)

    # Root health check (for scripts/testing)
    @app.route("/")
    def root():
        return jsonify({
            "service": "VerifyAI API",
            "status": "running",
            "docs": "/api/health",
        })

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=config.DEBUG, port=5000, host="0.0.0.0")
