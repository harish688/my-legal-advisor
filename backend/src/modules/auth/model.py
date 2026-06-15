"""User model — SQLAlchemy ORM mapping for users table."""
from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.base_entity import Base, BaseEntity
from src.core.enums import KycStatus, UserRole


class User(Base, BaseEntity):
    """User entity — all roles in one table, type-discriminated by role."""

    __tablename__ = "users"

    phone: Mapped[str] = mapped_column(
        String(15), unique=True, nullable=False, index=True
    )
    email: Mapped[str | None] = mapped_column(
        String(255), unique=True, nullable=True, index=True
    )
    full_name: Mapped[str | None] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(
        String(20), nullable=False, default=UserRole.BUYER
    )
    avatar_url: Mapped[str | None] = mapped_column(String(512))
    is_phone_verified: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    is_email_verified: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    is_kyc_verified: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    kyc_status: Mapped[KycStatus] = mapped_column(
        String(20), nullable=False, default=KycStatus.NOT_STARTED
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True
    )
    last_login_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
