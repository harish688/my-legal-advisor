"""Verification models — requests, reports, findings."""
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, Date, DateTime, Integer, Numeric, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from src.core.base_entity import Base, BaseEntity


class VerificationRequest(Base, BaseEntity):
    __tablename__ = "verification_requests"

    property_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False, index=True)
    user_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False, index=True)
    verification_type: Mapped[str] = mapped_column(String(20), nullable=False, default="BASIC_TITLE")
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="DRAFT", index=True)
    assigned_lawyer_id: Mapped[uuid.UUID | None] = mapped_column(PG_UUID(as_uuid=True), index=True)
    priority: Mapped[str] = mapped_column(String(10), nullable=False, default="NORMAL")
    total_amount: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    payment_id: Mapped[uuid.UUID | None] = mapped_column(PG_UUID(as_uuid=True))
    ai_processing_started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ai_processing_completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    lawyer_assigned_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    lawyer_started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    lawyer_completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    due_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    cancellation_reason: Mapped[str | None] = mapped_column(Text)


class VerificationReport(Base):
    __tablename__ = "verification_reports"

    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    request_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False, index=True)
    overall_status: Mapped[str] = mapped_column(String(10), nullable=False)
    risk_score: Mapped[int] = mapped_column(Integer, nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    title_chain_valid: Mapped[bool | None] = mapped_column(Boolean)
    encumbrance_clear: Mapped[bool | None] = mapped_column(Boolean)
    litigation_clear: Mapped[bool | None] = mapped_column(Boolean)
    revenue_records_valid: Mapped[bool | None] = mapped_column(Boolean)
    rera_verified: Mapped[bool | None] = mapped_column(Boolean)
    municipal_records_valid: Mapped[bool | None] = mapped_column(Boolean)
    lawyer_remarks: Mapped[str | None] = mapped_column(Text)
    lawyer_signed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    report_pdf_key: Mapped[str | None] = mapped_column(String(512))
    report_qr_hash: Mapped[str | None] = mapped_column(String(256))
    is_bank_accepted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    valid_until: Mapped[datetime | None] = mapped_column(Date)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class VerificationFinding(Base):
    __tablename__ = "verification_findings"

    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    report_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(30), nullable=False)
    severity: Mapped[str] = mapped_column(String(20), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    evidence: Mapped[str | None] = mapped_column(Text)
    source: Mapped[str | None] = mapped_column(String(100))
    document_id: Mapped[uuid.UUID | None] = mapped_column(PG_UUID(as_uuid=True))
    is_resolved: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    resolved_notes: Mapped[str | None] = mapped_column(Text)
    sequence_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
