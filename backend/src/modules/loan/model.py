"""Loan models."""
import uuid
from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import Boolean, Date, DateTime, Integer, Numeric, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column
from src.core.base_entity import Base, BaseEntity


class LoanApplication(Base, BaseEntity):
    __tablename__ = "loan_applications"
    user_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False, index=True)
    property_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False, index=True)
    verification_report_id: Mapped[uuid.UUID | None] = mapped_column(PG_UUID(as_uuid=True))
    loan_type: Mapped[str] = mapped_column(String(30), nullable=False)
    requested_amount: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    tenure_months: Mapped[int] = mapped_column(Integer, nullable=False)
    employment_type: Mapped[str] = mapped_column(String(30), nullable=False)
    monthly_income: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    annual_income: Mapped[Decimal | None] = mapped_column(Numeric(15, 2))
    employer_name: Mapped[str | None] = mapped_column(String(255))
    work_experience_years: Mapped[int | None] = mapped_column(Integer)
    existing_emi: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("0"))
    credit_score: Mapped[int | None] = mapped_column(Integer)
    co_applicant_name: Mapped[str | None] = mapped_column(String(255))
    co_applicant_income: Mapped[Decimal | None] = mapped_column(Numeric(15, 2))
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="DRAFT", index=True)
    notes: Mapped[str | None] = mapped_column(Text)


class BankPartner(Base):
    __tablename__ = "bank_partners"
    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    short_name: Mapped[str] = mapped_column(String(50), nullable=False)
    logo_url: Mapped[str | None] = mapped_column(String(512))
    bank_type: Mapped[str] = mapped_column(String(50), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    commission_percentage: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class BankOffer(Base):
    __tablename__ = "bank_offers"
    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    loan_application_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False, index=True)
    bank_partner_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False, index=True)
    interest_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    processing_fee: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    approved_amount: Mapped[Decimal | None] = mapped_column(Numeric(15, 2))
    approved_tenure_months: Mapped[int | None] = mapped_column(Integer)
    emi_amount: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    total_interest: Mapped[Decimal | None] = mapped_column(Numeric(15, 2))
    total_payable: Mapped[Decimal | None] = mapped_column(Numeric(15, 2))
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="PENDING", index=True)
    sanction_letter_key: Mapped[str | None] = mapped_column(String(512))
    offer_valid_until: Mapped[date | None] = mapped_column(Date)
    user_accepted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    decline_reason: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
