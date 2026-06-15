"""MyLegalAdvisor — FastAPI Application Bootstrap.

Registers: middleware, CORS, error handlers, health endpoints, and all module routers.
"""
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse

from src.config.settings import settings
from src.core.logger import setup_logging, logger
from src.core.response import register_error_handlers, success_response


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application startup and shutdown events."""
    setup_logging()
    logger.info(
        "Starting application",
        app=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT,
    )
    yield
    logger.info("Shutting down application")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
        redoc_url="/redoc" if settings.ENVIRONMENT != "production" else None,
        default_response_class=ORJSONResponse,
        lifespan=lifespan,
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Global error handlers
    register_error_handlers(app)

    # Health endpoints
    @app.get("/health", tags=["Health"])
    async def health_check():
        """Liveness probe — is the app running?"""
        return success_response(data={"status": "ok"})

    @app.get("/health/ready", tags=["Health"])
    async def readiness_check():
        """Readiness probe — are dependencies connected?"""
        checks: dict[str, str] = {}

        # Check database
        try:
            from src.db.session import engine
            async with engine.connect() as conn:
                await conn.execute(__import__("sqlalchemy").text("SELECT 1"))
            checks["database"] = "ok"
        except Exception:
            checks["database"] = "error"

        # Check Redis
        try:
            import redis.asyncio as aioredis
            r = aioredis.from_url(settings.REDIS_URL)
            await r.ping()
            await r.close()
            checks["redis"] = "ok"
        except Exception:
            checks["redis"] = "error"

        all_ok = all(v == "ok" for v in checks.values())
        status_code = 200 if all_ok else 503
        return ORJSONResponse(
            content={"success": all_ok, "data": checks},
            status_code=status_code,
        )

    # Register module routers
    _register_routers(app)

    return app


def _register_routers(app: FastAPI) -> None:
    """Register all module routers with /api/v1 prefix."""
    # Import routers here to avoid circular imports
    # Each module's routes.py exports a `router` FastAPI APIRouter

    # Auth module
    from src.modules.auth.routes import router as auth_router
    app.include_router(auth_router, prefix="/api/v1/auth", tags=["Auth"])

    # User module
    from src.modules.user.routes import router as user_router
    app.include_router(user_router, prefix="/api/v1/users", tags=["Users"])

    # Property module
    from src.modules.property.routes import router as property_router
    app.include_router(property_router, prefix="/api/v1/properties", tags=["Properties"])

    # Verification module
    from src.modules.verification.routes import router as verification_router
    app.include_router(verification_router, prefix="/api/v1/verifications", tags=["Verifications"])

    # Loan module
    from src.modules.loan.routes import router as loan_router
    app.include_router(loan_router, prefix="/api/v1/loans", tags=["Loans"])

    # Lawyer module
    from src.modules.lawyer.routes import router as lawyer_router
    app.include_router(lawyer_router, prefix="/api/v1/lawyers", tags=["Lawyers"])

    # Payment module
    from src.modules.payment.routes import router as payment_router
    app.include_router(payment_router, prefix="/api/v1/payments", tags=["Payments"])

    # Notification module
    from src.modules.notification.routes import router as notification_router
    app.include_router(notification_router, prefix="/api/v1/notifications", tags=["Notifications"])

    # Admin module
    from src.modules.admin.routes import router as admin_router
    app.include_router(admin_router, prefix="/api/v1/admin", tags=["Admin"])

    # Config module
    from src.modules.config_mgmt.routes import router as config_router
    app.include_router(config_router, prefix="/api/v1/config", tags=["Config"])

    # CMS module
    from src.modules.cms.routes import router as cms_router
    app.include_router(cms_router, prefix="/api/v1/cms", tags=["CMS"])

    # Support module
    from src.modules.support.routes import router as support_router
    app.include_router(support_router, prefix="/api/v1/support/tickets", tags=["Support"])

    # Wallet module
    from src.modules.wallet.routes import router as wallet_router
    app.include_router(wallet_router, prefix="/api/v1/wallet", tags=["Wallet"])

    # Referral module
    from src.modules.referral.routes import router as referral_router
    app.include_router(referral_router, prefix="/api/v1/referrals", tags=["Referrals"])
app = create_app()
