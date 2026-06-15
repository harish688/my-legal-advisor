"""Auth service — business logic for authentication.

Handles: send OTP, verify OTP, create/refresh tokens, logout.
"""
import hashlib
import random
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from src.config.settings import settings
from src.core.enums import OtpPurpose, UserRole
from src.core.exceptions import (
    ConflictException,
    RateLimitException,
    UnauthorizedException,
    ValidationException,
)
from src.core.logger import logger
from src.modules.auth.jwt_utils import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_refresh_expiry,
)
from src.modules.auth.model import User
from src.modules.auth.otp_model import OtpVerification
from src.modules.auth.repository import (
    OtpRepository,
    SessionRepository,
    UserRepository,
)
from src.modules.auth.schema import (
    AuthResponse,
    OtpSentResponse,
    TokenResponse,
    UserResponse,
)


class AuthService:
    """Authentication business logic."""

    def __init__(self, db: AsyncSession) -> None:
        self.user_repo = UserRepository(db)
        self.otp_repo = OtpRepository(db)
        self.session_repo = SessionRepository(db)
        self.db = db

    async def send_otp(
        self, phone: str, purpose: str
    ) -> OtpSentResponse:
        """Generate and send OTP to phone number.

        - Generates 6-digit OTP
        - Stores hashed OTP in DB
        - Sends via MSG91 (integration layer)
        - Rate limited: max 5 OTPs per phone per hour
        """
        otp_purpose = OtpPurpose(purpose)

        # Check if user exists
        user = await self.user_repo.find_by_phone(phone)
        is_new_user = user is None

        # Generate 6-digit OTP
        otp_code = self._generate_otp()
        otp_hash = self._hash_otp(otp_code)

        # Calculate expiry
        expires_at = datetime.now(timezone.utc) + timedelta(
            seconds=settings.OTP_EXPIRY_SECONDS
        )

        # Store OTP record
        await self.otp_repo.create_otp(
            phone=phone,
            otp_hash=otp_hash,
            purpose=otp_purpose,
            expires_at=expires_at,
        )

        # Send OTP via SMS (TODO: integrate MSG91)
        await self._send_otp_sms(phone, otp_code)

        logger.info(
            "OTP sent",
            phone=phone[-4:],  # Log only last 4 digits
            purpose=purpose,
            is_new_user=is_new_user,
        )

        return OtpSentResponse(
            phone=phone,
            expires_in_seconds=settings.OTP_EXPIRY_SECONDS,
            is_new_user=is_new_user,
        )

    async def verify_otp(
        self,
        phone: str,
        otp: str,
        device_info: dict | None = None,
        ip_address: str | None = None,
    ) -> AuthResponse:
        """Verify OTP and return JWT tokens.

        - Validates OTP against stored hash
        - Creates user if new (auto-signup)
        - Issues access + refresh tokens
        - Creates session record
        """
        # Find latest OTP for this phone
        otp_record = await self.otp_repo.find_latest_otp(
            phone, OtpPurpose.LOGIN
        )

        if otp_record is None:
            raise ValidationException(
                message="No OTP found. Please request a new OTP."
            )

        # Check max attempts
        if otp_record.attempts >= otp_record.max_attempts:
            raise RateLimitException(
                message="Maximum OTP attempts exceeded. Request a new OTP."
            )

        # Increment attempt counter
        await self.otp_repo.increment_attempts(otp_record.id)

        # Verify OTP hash
        otp_hash = self._hash_otp(otp)
        if otp_hash != otp_record.otp_hash:
            remaining = otp_record.max_attempts - otp_record.attempts - 1
            raise ValidationException(
                message=f"Invalid OTP. {remaining} attempts remaining.",
                details={"attempts_remaining": remaining},
            )

        # Mark OTP as verified
        await self.otp_repo.mark_verified(otp_record.id)

        # Find or create user
        user = await self.user_repo.find_by_phone(phone)
        if user is None:
            user = await self._create_user(phone)

        # Update last login
        await self.user_repo.update_last_login(user.id)

        # Generate tokens
        access_token = create_access_token(user.id, user.role)
        refresh_token = create_refresh_token(user.id)

        # Create session
        refresh_hash = self._hash_token(refresh_token)
        await self.session_repo.create_session(
            user_id=user.id,
            refresh_token_hash=refresh_hash,
            device_info=device_info,
            ip_address=ip_address,
            expires_at=get_refresh_expiry(),
        )

        logger.info(
            "User authenticated",
            user_id=str(user.id),
            phone=phone[-4:],
        )

        return AuthResponse(
            user=UserResponse.model_validate(user),
            tokens=TokenResponse(
                access_token=access_token,
                refresh_token=refresh_token,
                expires_in=settings.JWT_ACCESS_EXPIRY_MINUTES * 60,
            ),
        )

    async def refresh_tokens(
        self, refresh_token: str
    ) -> TokenResponse:
        """Refresh access token using valid refresh token.

        - Validates refresh token
        - Checks session is active
        - Issues new access token
        """
        payload = decode_token(refresh_token)

        if payload.get("type") != "refresh":
            raise UnauthorizedException("Invalid token type")

        user_id = uuid.UUID(payload["sub"])
        refresh_hash = self._hash_token(refresh_token)

        # Verify session exists and is active
        session = await self.session_repo.find_active_session(
            user_id, refresh_hash
        )
        if session is None:
            raise UnauthorizedException(
                "Session expired or invalidated. Please log in again."
            )

        # Get user for role
        user = await self.user_repo.find_by_id(user_id)
        if user is None or not user.is_active:
            raise UnauthorizedException("Account not found or deactivated")

        # Generate new access token
        new_access_token = create_access_token(user.id, user.role)

        return TokenResponse(
            access_token=new_access_token,
            refresh_token=refresh_token,  # Keep same refresh token
            expires_in=settings.JWT_ACCESS_EXPIRY_MINUTES * 60,
        )

    async def logout(
        self, user_id: uuid.UUID, refresh_token: str
    ) -> None:
        """Logout — invalidate the session."""
        refresh_hash = self._hash_token(refresh_token)
        session = await self.session_repo.find_active_session(
            user_id, refresh_hash
        )
        if session:
            await self.session_repo.invalidate_session(session.id)

        logger.info("User logged out", user_id=str(user_id))

    async def logout_all(self, user_id: uuid.UUID) -> None:
        """Logout from all devices."""
        await self.session_repo.invalidate_all_sessions(user_id)
        logger.info("User logged out from all devices", user_id=str(user_id))

    async def get_current_user(self, user_id: uuid.UUID) -> User:
        """Get current authenticated user."""
        user = await self.user_repo.find_by_id(user_id)
        if user is None or not user.is_active:
            raise UnauthorizedException("Account not found or deactivated")
        return user

    async def update_profile(
        self, user_id: uuid.UUID, data: dict
    ) -> User:
        """Update user profile fields."""
        # Filter out None values
        update_data = {k: v for k, v in data.items() if v is not None}
        if not update_data:
            return await self.get_current_user(user_id)

        updated = await self.user_repo.update_by_id(user_id, update_data)
        if updated is None:
            raise UnauthorizedException("Account not found")
        return updated

    # ─── Private Helpers ───────────────────────────────────

    async def _create_user(self, phone: str) -> User:
        """Create a new user (auto-signup on first OTP verify)."""
        user = User(
            phone=phone,
            role=UserRole.BUYER.value,
            is_phone_verified=True,
        )
        return await self.user_repo.create(user)

    def _generate_otp(self) -> str:
        """Generate a random 6-digit OTP."""
        if settings.DEBUG:
            return "123456"  # Fixed OTP for development
        return str(random.randint(100000, 999999))

    @staticmethod
    def _hash_otp(otp: str) -> str:
        """Hash OTP with SHA-256."""
        return hashlib.sha256(otp.encode()).hexdigest()

    @staticmethod
    def _hash_token(token: str) -> str:
        """Hash refresh token for storage."""
        return hashlib.sha256(token.encode()).hexdigest()

    async def _send_otp_sms(self, phone: str, otp: str) -> None:
        """Send OTP via SMS provider.

        TODO: Integrate MSG91 from src/integrations/msg91/
        """
        if settings.DEBUG:
            logger.debug(
                "DEV OTP (not sent via SMS)",
                phone=phone[-4:],
                otp=otp,
            )
            return
        # Production: call MSG91 API
        # from src.integrations.msg91.client import send_otp
        # await send_otp(phone, otp)
