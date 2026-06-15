"""Auth schemas — Pydantic models for request/response validation.

Separate schemas for: SendOTP, VerifyOTP, TokenResponse, UserResponse, ProfileUpdate.
"""
import uuid
from datetime import datetime

from pydantic import BaseModel, Field, field_validator
import re

from src.core.enums import KycStatus, UserRole


# ─── Request Schemas ───────────────────────────────────────

class SendOtpRequest(BaseModel):
    """Request to send OTP to a phone number."""

    phone: str = Field(
        ...,
        min_length=10,
        max_length=15,
        description="Phone number with country code (e.g., +919876543210)",
        examples=["+919876543210"],
    )
    purpose: str = Field(
        default="LOGIN",
        description="Purpose: LOGIN, SIGNUP, TRANSACTION",
    )

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        """Validate Indian phone number format."""
        pattern = r"^\+91[6-9]\d{9}$"
        if not re.match(pattern, v):
            raise ValueError(
                "Invalid phone number. Use format: +91XXXXXXXXXX"
            )
        return v


class VerifyOtpRequest(BaseModel):
    """Request to verify OTP and get tokens."""

    phone: str = Field(..., min_length=10, max_length=15)
    otp: str = Field(
        ..., min_length=6, max_length=6, description="6-digit OTP"
    )
    device_info: dict | None = Field(
        default=None,
        description="Device metadata for session tracking",
    )

    @field_validator("otp")
    @classmethod
    def validate_otp(cls, v: str) -> str:
        """OTP must be exactly 6 digits."""
        if not v.isdigit() or len(v) != 6:
            raise ValueError("OTP must be exactly 6 digits")
        return v


class RefreshTokenRequest(BaseModel):
    """Request to refresh access token."""

    refresh_token: str = Field(..., description="Refresh token")


class UpdateProfileRequest(BaseModel):
    """Request to update user profile."""

    full_name: str | None = Field(
        default=None, min_length=2, max_length=255
    )
    email: str | None = Field(default=None, max_length=255)
    avatar_url: str | None = Field(default=None, max_length=512)


# ─── Response Schemas ──────────────────────────────────────

class TokenResponse(BaseModel):
    """JWT token pair response."""

    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int = Field(description="Access token expiry in seconds")


class UserResponse(BaseModel):
    """User data response — safe for client consumption."""

    id: uuid.UUID
    phone: str
    email: str | None = None
    full_name: str | None = None
    role: UserRole
    avatar_url: str | None = None
    is_phone_verified: bool
    is_email_verified: bool
    is_kyc_verified: bool
    kyc_status: KycStatus
    is_active: bool
    last_login_at: datetime | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class AuthResponse(BaseModel):
    """Combined auth response — user + tokens."""

    user: UserResponse
    tokens: TokenResponse


class OtpSentResponse(BaseModel):
    """Response after OTP is sent."""

    message: str = "OTP sent successfully"
    phone: str
    expires_in_seconds: int
    is_new_user: bool = False


class MeResponse(BaseModel):
    """Current user profile response."""

    user: UserResponse
