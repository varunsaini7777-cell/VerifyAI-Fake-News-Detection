"""
Custom error classes and error handlers for the Fake News Detection API.
"""

from flask import jsonify
from typing import Optional, Tuple, Dict, Any


class APIError(Exception):
    """Base API error class."""

    def __init__(
        self,
        message: str,
        status_code: int = 400,
        error_code: Optional[str] = None,
        details: Optional[str] = None
    ):
        """
        Initialize API error.

        Args:
            message: Error message
            status_code: HTTP status code
            error_code: Custom error code
            details: Additional error details
        """
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_code = error_code or 'API_ERROR'
        self.details = details

    def to_dict(self) -> Dict[str, Any]:
        """Convert error to dictionary."""
        data = {
            'error': self.message,
            'code': self.error_code,
            'status': self.status_code
        }
        if self.details:
            data['details'] = self.details
        return data

    def get_response(self) -> Tuple[Dict[str, Any], int]:
        """Get Flask response tuple."""
        return self.to_dict(), self.status_code


class ValidationError(APIError):
    """Input validation error."""

    def __init__(self, message: str, details: Optional[str] = None):
        super().__init__(
            message,
            status_code=400,
            error_code='VALIDATION_ERROR',
            details=details
        )


class NotFoundError(APIError):
    """Resource not found error."""

    def __init__(self, message: str = "Resource not found", details: Optional[str] = None):
        super().__init__(
            message,
            status_code=404,
            error_code='NOT_FOUND',
            details=details
        )


class ModelLoadError(APIError):
    """ML model loading error."""

    def __init__(self, message: str = "Failed to load ML model", details: Optional[str] = None):
        super().__init__(
            message,
            status_code=503,
            error_code='MODEL_LOAD_ERROR',
            details=details
        )


class PredictionError(APIError):
    """Prediction service error."""

    def __init__(self, message: str = "Prediction failed", details: Optional[str] = None):
        super().__init__(
            message,
            status_code=500,
            error_code='PREDICTION_ERROR',
            details=details
        )


class DatabaseError(APIError):
    """Database operation error."""

    def __init__(self, message: str = "Database error", details: Optional[str] = None):
        super().__init__(
            message,
            status_code=500,
            error_code='DATABASE_ERROR',
            details=details
        )


class ExternalServiceError(APIError):
    """External API service error."""

    def __init__(self, service_name: str, message: str = None, details: Optional[str] = None):
        msg = message or f"External service '{service_name}' error"
        super().__init__(
            msg,
            status_code=503,
            error_code='EXTERNAL_SERVICE_ERROR',
            details=details
        )


def register_error_handlers(app):
    """Register error handlers with Flask app."""

    @app.errorhandler(APIError)
    def handle_api_error(error: APIError):
        """Handle API errors."""
        return jsonify(error.to_dict()), error.status_code

    @app.errorhandler(400)
    def handle_bad_request(error):
        """Handle bad requests."""
        return jsonify({
            'error': 'Bad request',
            'code': 'BAD_REQUEST',
            'status': 400
        }), 400

    @app.errorhandler(404)
    def handle_not_found(error):
        """Handle not found."""
        return jsonify({
            'error': 'Not found',
            'code': 'NOT_FOUND',
            'status': 404
        }), 404

    @app.errorhandler(500)
    def handle_server_error(error):
        """Handle server error."""
        return jsonify({
            'error': 'Internal server error',
            'code': 'SERVER_ERROR',
            'status': 500
        }), 500

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        """Handle unexpected errors."""
        # Log the full error for debugging
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Unexpected error: {str(error)}", exc_info=True)

        return jsonify({
            'error': 'An unexpected error occurred',
            'code': 'INTERNAL_ERROR',
            'status': 500
        }), 500
