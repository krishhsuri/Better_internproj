"""Centralized error handling for consistent JSON error responses."""
import logging
from flask import Flask, jsonify
from marshmallow import ValidationError

logger = logging.getLogger(__name__)


class AppError(Exception):
    """Base application error with HTTP status code."""

    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class NotFoundError(AppError):
    """Resource not found."""

    def __init__(self, message: str = "Resource not found"):
        super().__init__(message, status_code=404)


class ConflictError(AppError):
    """Duplicate or conflicting resource."""

    def __init__(self, message: str = "Resource already exists"):
        super().__init__(message, status_code=409)


class AuthError(AppError):
    """Authentication / authorization failure."""

    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, status_code=401)


class BusinessRuleError(AppError):
    """A business rule was violated."""

    def __init__(self, message: str):
        super().__init__(message, status_code=422)


def register_error_handlers(app: Flask) -> None:
    """Register global error handlers on the Flask app."""

    @app.errorhandler(AppError)
    def handle_app_error(error: AppError):
        logger.warning("AppError: %s (status=%d)", error.message, error.status_code)
        return jsonify({"error": error.__class__.__name__, "message": error.message}), error.status_code

    @app.errorhandler(ValidationError)
    def handle_validation_error(error: ValidationError):
        logger.warning("ValidationError: %s", error.messages)
        return jsonify({"error": "ValidationError", "message": error.messages}), 400

    @app.errorhandler(404)
    def handle_404(_):
        return jsonify({"error": "NotFound", "message": "The requested URL was not found"}), 404

    @app.errorhandler(500)
    def handle_500(error):
        logger.exception("Internal server error: %s", error)
        return jsonify({"error": "InternalServerError", "message": "An unexpected error occurred"}), 500
