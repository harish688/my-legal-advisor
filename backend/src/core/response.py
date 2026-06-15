"""Standard API response envelope and error handler.

Every response follows: { success, data, meta, error }.
"""
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import ORJSONResponse

from src.core.exceptions import AppException


def success_response(
    data: Any = None,
    meta: dict | None = None,
    status_code: int = 200,
) -> ORJSONResponse:
    """Wrap data in standard success envelope."""
    body: dict[str, Any] = {"success": True, "data": data}
    if meta is not None:
        body["meta"] = meta
    return ORJSONResponse(content=body, status_code=status_code)


def error_response(
    message: str,
    error_code: str = "ERROR",
    status_code: int = 500,
    details: dict | None = None,
) -> ORJSONResponse:
    """Wrap error in standard error envelope."""
    body: dict[str, Any] = {
        "success": False,
        "data": None,
        "error": {
            "code": error_code,
            "message": message,
        },
    }
    if details:
        body["error"]["details"] = details
    return ORJSONResponse(content=body, status_code=status_code)


def register_error_handlers(app: FastAPI) -> None:
    """Register global exception handlers on the FastAPI app."""

    @app.exception_handler(AppException)
    async def app_exception_handler(
        request: Request, exc: AppException
    ) -> ORJSONResponse:
        """Handle all domain exceptions."""
        return error_response(
            message=exc.message,
            error_code=exc.error_code,
            status_code=exc.status_code,
            details=exc.details,
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(
        request: Request, exc: Exception
    ) -> ORJSONResponse:
        """Catch-all for unhandled exceptions. Never expose stack traces in production."""
        from src.config.settings import settings
        from src.core.logger import logger

        logger.error(
            "Unhandled exception",
            error=str(exc),
            path=str(request.url),
            method=request.method,
        )

        message = (
            str(exc) if settings.DEBUG else "An unexpected error occurred"
        )
        return error_response(
            message=message,
            error_code="INTERNAL_ERROR",
            status_code=500,
        )
