"""Flask application factory."""
import logging
import time
from flask import Flask, g, request as flask_request
from flask_cors import CORS

from app.config import config_by_name
from app.extensions import db, migrate, jwt
from app.errors import register_error_handlers


def create_app(config_name: str = "development") -> Flask:
    """Create and configure the Flask application.

    Args:
        config_name: Configuration environment name (development, testing, production).

    Returns:
        Configured Flask application instance.
    """
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    # Register error handlers
    register_error_handlers(app)

    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.categories import categories_bp
    from app.routes.expenses import expenses_bp
    from app.routes.analytics import analytics_bp
    from app.routes.health import health_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(categories_bp, url_prefix="/api/categories")
    app.register_blueprint(expenses_bp, url_prefix="/api/expenses")
    app.register_blueprint(analytics_bp, url_prefix="/api/analytics")
    app.register_blueprint(health_bp, url_prefix="/api/health")

    # ── Request logging for observability ────────────────────────
    request_logger = logging.getLogger("request")

    @app.before_request
    def start_timer():
        g.start_time = time.time()

    @app.after_request
    def log_request(response):
        duration_ms = (time.time() - g.get("start_time", time.time())) * 1000
        request_logger.info(
            "%s %s %s %.0fms",
            flask_request.method,
            flask_request.path,
            response.status_code,
            duration_ms,
        )
        return response

    return app
