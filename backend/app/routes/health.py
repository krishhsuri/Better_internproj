"""Health check route — verify app and database status."""
from flask import Blueprint, jsonify

from app.extensions import db

health_bp = Blueprint("health", __name__)


@health_bp.route("", methods=["GET"])
def health_check():
    """Return application health status including database connectivity.

    Returns 200 if healthy, 503 if the database is unreachable.
    """
    status = {"status": "healthy", "database": "connected"}

    try:
        db.session.execute(db.text("SELECT 1"))
    except Exception:
        status["status"] = "unhealthy"
        status["database"] = "disconnected"
        return jsonify(status), 503

    return jsonify(status), 200
