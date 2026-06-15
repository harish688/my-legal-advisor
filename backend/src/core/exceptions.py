"""Application exceptions — domain-specific error types.

All extend AppException. Global handler catches these and returns standard envelope.
Error messages are actionable: WHAT failed + HOW to fix.
"""
from typing import Any


class AppException(Exception):
    """Base application exception."""

    status_code: int = 500
    error_code: str = "INTERNAL_ERROR"

    def __init__(
        self,
        message: str = "An unexpected error occurred",
        details: dict[str, Any] | None = None,
    ) -> None:
        self.message = message
        self.details = details
        super().__init__(message)


class NotFoundException(AppException):
    """Resource not found (404)."""

    status_code = 404
    error_code = "NOT_FOUND"

    def __init__(self, message: str = "Resource not found") -> None:
        super().__init__(message=message)


class ConflictException(AppException):
    """Resource conflict — duplicate or version mismatch (409)."""

    status_code = 409
    error_code = "CONFLICT"

    def __init__(self, message: str = "Resource conflict") -> None:
        super().__init__(message=message)


class ForbiddenException(AppException):
    """Insufficient permissions (403)."""

    status_code = 403
    error_code = "FORBIDDEN"

    def __init__(
        self, message: str = "You do not have permission to perform this action"
    ) -> None:
        super().__init__(message=message)


class UnauthorizedException(AppException):
    """Authentication required or failed (401)."""

    status_code = 401
    error_code = "UNAUTHORIZED"

    def __init__(
        self, message: str = "Authentication required. Please log in."
    ) -> None:
        super().__init__(message=message)


class ValidationException(AppException):
    """Input validation failed (422)."""

    status_code = 422
    error_code = "VALIDATION_ERROR"

    def __init__(
        self,
        message: str = "Validation failed",
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message=message, details=details)


class RateLimitException(AppException):
    """Too many requests (429)."""

    status_code = 429
    error_code = "RATE_LIMIT_EXCEEDED"

    def __init__(
        self,
        message: str = "Too many requests. Please try again later.",
    ) -> None:
        super().__init__(message=message)


class IntegrationException(AppException):
    """Third-party service failure (502)."""

    status_code = 502
    error_code = "INTEGRATION_ERROR"

    def __init__(
        self,
        message: str = "External service is unavailable. Please try again.",
        service_name: str = "Unknown",
    ) -> None:
        super().__init__(
            message=message, details={"service": service_name}
        )
