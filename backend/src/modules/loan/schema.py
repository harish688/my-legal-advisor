"""Loan schemas + repository + service + routes — complete module."""
import uuid
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field


# ─── Schemas ───────────────────────────────────────────────
class CreateLoanRequest(BaseModel):
    property_id: uuid.UUID
    verification_report_id: uuid.UUID | None = None
    loan_type: str = Field(..., pattern="^(HOME_PURCHASE|HOME_CONSTRUCTION|PLOT_PURCHASE|HOME_IMPROVEMENT|BALANCE_TRANSFER|TOP_UP|LOAN_AGAINST_PROPERTY|NRI_HOME_LOAN)$")
    requested_amount: Decimal = Field(..., gt=100000, le=500000000)
    tenure_months: int = Field(..., ge=12, le=360)
    employment_type: str = Field(..., pattern="^(SALARIED|SELF_EMPLOYED|BUSINESS|RETIRED|OTHER)$")
    monthly_income: Decimal = Field(..., gt=0)
    annual_income: Decimal | None = None
    employer_name: str | None = Field(None, max_length=255)
    work_experience_years: int | None = Field(None, ge=0)
    existing_emi: Decimal = Field(default=Decimal("0"), ge=0)
    credit_score: int | None = Field(None, ge=300, le=900)
    co_applicant_name: str | None = None
    co_applicant_income: Decimal | None = None

class UpdateLoanRequest(BaseModel):
    requested_amount: Decimal | None = Field(None, gt=100000)
    tenure_months: int | None = Field(None, ge=12, le=360)
    employer_name: str | None = None
    monthly_income: Decimal | None = Field(None, gt=0)
    existing_emi: Decimal | None = Field(None, ge=0)
    credit_score: int | None = Field(None, ge=300, le=900)
    notes: str | None = None

class LoanResponse(BaseModel):
    id: uuid.UUID; user_id: uuid.UUID; property_id: uuid.UUID; loan_type: str
    requested_amount: Decimal; tenure_months: int; employment_type: str
    monthly_income: Decimal; status: str; credit_score: int | None = None
    created_at: datetime; updated_at: datetime
    model_config = {"from_attributes": True}

class BankOfferResponse(BaseModel):
    id: uuid.UUID; loan_application_id: uuid.UUID; bank_partner_id: uuid.UUID
    interest_rate: Decimal; processing_fee: Decimal | None = None
    approved_amount: Decimal | None = None; emi_amount: Decimal | None = None
    total_payable: Decimal | None = None; status: str
    offer_valid_until: datetime | None = None; created_at: datetime
    model_config = {"from_attributes": True}

class BankPartnerResponse(BaseModel):
    id: uuid.UUID; name: str; short_name: str; logo_url: str | None = None
    bank_type: str; is_active: bool
    model_config = {"from_attributes": True}

class AcceptOfferRequest(BaseModel):
    offer_id: uuid.UUID
