"""Property model — SQLAlchemy ORM mapping."""
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, Integer, Numeric, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from src.core.base_entity import Base, BaseEntity


class Property(Base, BaseEntity):
    """Property entity — core of the platform."""

    __tablename__ = "properties"

    user_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    property_type: Mapped[str] = mapped_column(String(30), nullable=False)
    address_line1: Mapped[str] = mapped_column(String(500), nullable=False)
    address_line2: Mapped[str | None] = mapped_column(String(500))
    landmark: Mapped[str | None] = mapped_column(String(255))
    city: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    district: Mapped[str | None] = mapped_column(String(100))
    state: Mapped[str] = mapped_column(String(100), nullable=False)
    pincode: Mapped[str] = mapped_column(String(6), nullable=False)
    survey_number: Mapped[str | None] = mapped_column(String(100))
    plot_number: Mapped[str | None] = mapped_column(String(100))
    ward_number: Mapped[str | None] = mapped_column(String(50))
    village: Mapped[str | None] = mapped_column(String(100))
    taluk: Mapped[str | None] = mapped_column(String(100))
    latitude: Mapped[Decimal | None] = mapped_column(Numeric(10, 7))
    longitude: Mapped[Decimal | None] = mapped_column(Numeric(10, 7))
    area_sqft: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    built_up_area_sqft: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    carpet_area_sqft: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    year_built: Mapped[int | None] = mapped_column(Integer)
    num_floors: Mapped[int | None] = mapped_column(Integer)
    floor_number: Mapped[int | None] = mapped_column(Integer)
    num_bedrooms: Mapped[int | None] = mapped_column(Integer)
    estimated_value: Mapped[Decimal | None] = mapped_column(Numeric(15, 2))
    health_score: Mapped[int | None] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="ACTIVE")


class PropertyDocument(Base):
    """Property document — uploaded files with OCR status."""

    __tablename__ = "property_documents"

    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    property_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False, index=True)
    document_type: Mapped[str] = mapped_column(String(40), nullable=False)
    file_key: Mapped[str] = mapped_column(String(512), nullable=False)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    ocr_status: Mapped[str] = mapped_column(String(20), nullable=False, default="PENDING")
    ocr_extracted_data: Mapped[dict | None] = mapped_column(JSONB)
    ocr_raw_text: Mapped[str | None] = mapped_column(Text)
    ocr_confidence: Mapped[Decimal | None] = mapped_column(Numeric(5, 4))
    ai_classification: Mapped[str | None] = mapped_column(String(40))
    ai_classification_confidence: Mapped[Decimal | None] = mapped_column(Numeric(5, 4))
    language: Mapped[str] = mapped_column(String(20), default="en")
    page_count: Mapped[int] = mapped_column(Integer, default=1)
    is_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    verified_by: Mapped[uuid.UUID | None] = mapped_column(PG_UUID(as_uuid=True))
    uploaded_by: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
