"""Auth repository — database operations for auth flow.

Handles: user lookup/creation, OTP records, session management.
"""
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import select, update, and_
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.base_repository import BaseRepository
from src.core.enums import OtpPurpose
from src.modules.auth.model import User
from src.modules.auth.otp_model import OtpVerification, Session


class UserRepository(BaseRepository[User]):
    """Repository for User entity."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(User, db)

    async def find_by_phone(self, phone: str) -> User | None:
        """Find user by phone number."""
        stmt = select(User).where(
            User.phone == phone,
            User.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def find_by_email(self, email: str) -> User | None:
        """Find user by email."""
        stmt = select(User).where(
            User.email == email,
            User.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def update_last_login(self, user_id: uuid.UUID) -> None:
        """Update last login timestamp."""
        stmt = (
            update(User)
            .where(User.id == user_id)
            .values(last_login_at=datetime.now(timezone.utc))
        )
        await self.db.execute(stmt)


class OtpRepository:
    """Repository for OTP verification records."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create_otp(
        self,
        *,
        phone: str | None = None,
        email: str | None = None,
        otp_hash: str,
        purpose: OtpPurpose,
        expires_at: datetime,
    ) -> OtpVerification:
        """Create a new OTP record."""
        otp = OtpVerification(
            phone=phone,
            email=email,
            otp_hash=otp_hash,
            purpose=purpose.value,
            expires_at=expires_at,
        )
        self.db.add(otp)
        await self.db.flush()
        return otp

    async def find_latest_otp(
        self,
        phone: str,
        purpose: OtpPurpose,
    ) -> OtpVerification | None:
        """Find the latest unexpired, unverified OTP for a phone."""
        stmt = (
            select(OtpVerification)
            .where(
                OtpVerification.phone == phone,
                OtpVerification.purpose == purpose.value,
                OtpVerification.is_verified.is_(False),
                OtpVerification.expires_at > datetime.now(timezone.utc),
            )
            .order_by(OtpVerification.created_at.desc())
            .limit(1)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def increment_attempts(self, otp_id: uuid.UUID) -> None:
        """Increment OTP attempt counter."""
        stmt = (
            update(OtpVerification)
            .where(OtpVerification.id == otp_id)
            .values(attempts=OtpVerification.attempts + 1)
        )
        await self.db.execute(stmt)

    async def mark_verified(self, otp_id: uuid.UUID) -> None:
        """Mark OTP as verified."""
        stmt = (
            update(OtpVerification)
            .where(OtpVerification.id == otp_id)
            .values(
                is_verified=True,
                verified_at=datetime.now(timezone.utc),
            )
        )
        await self.db.execute(stmt)


class SessionRepository:
    """Repository for user sessions."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create_session(
        self,
        *,
        user_id: uuid.UUID,
        refresh_token_hash: str,
        device_info: dict | None,
        ip_address: str | None,
        expires_at: datetime,
    ) -> Session:
        """Create a new session."""
        session = Session(
            user_id=user_id,
            refresh_token_hash=refresh_token_hash,
            device_info=device_info,
            ip_address=ip_address,
            expires_at=expires_at,
        )
        self.db.add(session)
        await self.db.flush()
        return session

    async def find_active_session(
        self,
        user_id: uuid.UUID,
        refresh_token_hash: str,
    ) -> Session | None:
        """Find active session by user ID and refresh token hash."""
        stmt = select(Session).where(
            Session.user_id == user_id,
            Session.refresh_token_hash == refresh_token_hash,
            Session.is_active.is_(True),
            Session.expires_at > datetime.now(timezone.utc),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def invalidate_session(self, session_id: uuid.UUID) -> None:
        """Invalidate a session (logout)."""
        stmt = (
            update(Session)
            .where(Session.id == session_id)
            .values(is_active=False)
        )
        await self.db.execute(stmt)

    async def invalidate_all_sessions(self, user_id: uuid.UUID) -> None:
        """Invalidate all sessions for a user."""
        stmt = (
            update(Session)
            .where(
                Session.user_id == user_id,
                Session.is_active.is_(True),
            )
            .values(is_active=False)
        )
        await self.db.execute(stmt)
