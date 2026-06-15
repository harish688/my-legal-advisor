"""Lawyer models."""
import uuid
from datetime import datetime, time
from decimal import Decimal
from sqlalchemy import Boolean, Date, DateTime, Integer, Numeric, String, Text, Time, func
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column
from src.core.base_entity import Base


class LawyerProfile(Base):
    __tablename__ = "lawyer_profiles"
    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False, unique=True, index=True)
    bar_council_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    bar_council_state: Mapped[str | None] = mapped_column(String(100))
    enrollment_date: Mapped[datetime | None] = mapped_column(Date)
    license_file_key: Mapped[str | None] = mapped_column(String(512))
    license_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    bio: Mapped[str | None] = mapped_column(Text)
    experience_years: Mapped[int | None] = mapped_column(Integer)
    hourly_rate: Mapped[Decimal | None] = mapped_column(Numeric(8, 2))
    per_verification_rate: Mapped[Decimal | None] = mapped_column(Numeric(8, 2))
    avg_rating: Mapped[Decimal] = mapped_column(Numeric(3, 2), default=Decimal("0.00"))
    total_reviews: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_verifications: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_available: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    max_concurrent_reviews: Mapped[int] = mapped_column(Integer, nullable=False, default=5)
    current_active_reviews: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    cities_served: Mapped[dict] = mapped_column(JSONB, nullable=False, default=list)
    languages: Mapped[dict] = mapped_column(JSONB, nullable=False, default=lambda: ["English"])
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class LawyerReview(Base):
    __tablename__ = "lawyer_reviews"
    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lawyer_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False, index=True)
    reviewer_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    verification_id: Mapped[uuid.UUID | None] = mapped_column(PG_UUID(as_uuid=True))
    consultation_id: Mapped[uuid.UUID | None] = mapped_column(PG_UUID(as_uuid=True))
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str | None] = mapped_column(String(255))
    review_text: Mapped[str | None] = mapped_column(Text)
    is_verified_purchase: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_visible: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
