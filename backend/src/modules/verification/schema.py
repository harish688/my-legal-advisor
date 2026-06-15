"""Verification schemas."""
import uuid
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field


class CreateVerificationRequest(BaseModel):
    property_id: uuid.UUID
    verification_type: str = Field(default="BASIC_TITLE", pattern="^(BASIC_TITLE|COMPREHENSIVE|PREMIUM)$")
    priority: str = Field(default="NORMAL", pattern="^(LOW|NORMAL|HIGH|URGENT)$")


class VerificationRequestResponse(BaseModel):
    id: uuid.UUID
    property_id: uuid.UUID
    user_id: uuid.UUID
    verification_type: str
    status: str
    assigned_lawyer_id: uuid.UUID | None = None
    priority: str
    total_amount: Decimal | None = None
    due_date: datetime | None = None
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}


class VerificationReportResponse(BaseModel):
    id: uuid.UUID
    request_id: uuid.UUID
    overall_status: str
    risk_score: int
    summary: str
    title_chain_valid: bool | None = None
    encumbrance_clear: bool | None = None
    litigation_clear: bool | None = None
    revenue_records_valid: bool | None = None
    rera_verified: bool | None = None
    municipal_records_valid: bool | None = None
    lawyer_remarks: str | None = None
    report_pdf_key: str | None = None
    is_bank_accepted: bool
    valid_until: datetime | None = None
    version: int
    created_at: datetime
    model_config = {"from_attributes": True}


class FindingResponse(BaseModel):
    id: uuid.UUID
    report_id: uuid.UUID
    category: str
    severity: str
    title: str
    description: str
    evidence: str | None = None
    source: str | None = None
    is_resolved: bool
    sequence_order: int
    created_at: datetime
    model_config = {"from_attributes": True}


class CancelVerificationRequest(BaseModel):
    reason: str = Field(..., min_length=10, max_length=500)


class LawyerAssignRequest(BaseModel):
    """Admin assigns a lawyer to a verification."""
    lawyer_id: uuid.UUID


class SubmitReportRequest(BaseModel):
    """Lawyer submits verification report."""
    overall_status: str = Field(..., pattern="^(GREEN|YELLOW|RED)$")
    risk_score: int = Field(..., ge=0, le=100)
    summary: str = Field(..., min_length=20)
    title_chain_valid: bool | None = None
    encumbrance_clear: bool | None = None
    litigation_clear: bool | None = None
    revenue_records_valid: bool | None = None
    rera_verified: bool | None = None
    municipal_records_valid: bool | None = None
    lawyer_remarks: str | None = None
    findings: list["CreateFindingRequest"] = []


class CreateFindingRequest(BaseModel):
    category: str = Field(..., pattern="^(TITLE_CHAIN|ENCUMBRANCE|LITIGATION|REVENUE|RERA|MUNICIPAL|FRAUD_RISK|OTHER)$")
    severity: str = Field(..., pattern="^(INFO|LOW|MEDIUM|HIGH|CRITICAL)$")
    title: str = Field(..., max_length=255)
    description: str = Field(..., min_length=10)
    evidence: str | None = None
    source: str | None = None
