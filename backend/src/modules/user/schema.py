"""User schemas — Pydantic validation for profile, address, KYC."""
import uuid
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


# ─── Profile ───────────────────────────────────────────────

class ProfileResponse(BaseModel):
    """User profile response."""
    id: uuid.UUID
    user_id: uuid.UUID
    date_of_birth: date | None = None
    gender: str | None = None
    occupation: str | None = None
    annual_income: Decimal | None = None
    employer_name: str | None = None
    employment_type: str | None = None
    experience_years: int | None = None
    created_at: datetime
    model_config = {"from_attributes": True}


class UpdateProfileRequest(BaseModel):
    """Update profile request."""
    date_of_birth: date | None = None
    gender: str | None = Field(None, pattern="^(MALE|FEMALE|OTHER|PREFER_NOT_TO_SAY)$")
    occupation: str | None = Field(None, max_length=255)
    annual_income: Decimal | None = Field(None, ge=0, le=99999999999)
    employer_name: str | None = Field(None, max_length=255)
    employment_type: str | None = Field(None, pattern="^(SALARIED|SELF_EMPLOYED|BUSINESS|RETIRED|STUDENT|OTHER)$")
    experience_years: int | None = Field(None, ge=0, le=60)


# ─── Address ───────────────────────────────────────────────

class AddressResponse(BaseModel):
    """Address response."""
    id: uuid.UUID
    user_id: uuid.UUID
    label: str
    address_line1: str
    address_line2: str | None = None
    landmark: str | None = None
    city: str
    district: str | None = None
    state: str
    pincode: str
    is_primary: bool
    created_at: datetime
    model_config = {"from_attributes": True}


class CreateAddressRequest(BaseModel):
    """Create address request."""
    label: str = Field(default="HOME", pattern="^(HOME|OFFICE|OTHER)$")
    address_line1: str = Field(..., min_length=5, max_length=500)
    address_line2: str | None = Field(None, max_length=500)
    landmark: str | None = Field(None, max_length=255)
    city: str = Field(..., min_length=2, max_length=100)
    district: str | None = Field(None, max_length=100)
    state: str = Field(..., min_length=2, max_length=100)
    pincode: str = Field(..., min_length=6, max_length=6)
    is_primary: bool = False

    @field_validator("pincode")
    @classmethod
    def validate_pincode(cls, v: str) -> str:
        if not v.isdigit() or len(v) != 6:
            raise ValueError("Pincode must be exactly 6 digits")
        return v


class UpdateAddressRequest(BaseModel):
    """Update address request."""
    label: str | None = Field(None, pattern="^(HOME|OFFICE|OTHER)$")
    address_line1: str | None = Field(None, min_length=5, max_length=500)
    address_line2: str | None = Field(None, max_length=500)
    landmark: str | None = Field(None, max_length=255)
    city: str | None = Field(None, min_length=2, max_length=100)
    district: str | None = Field(None, max_length=100)
    state: str | None = Field(None, min_length=2, max_length=100)
    pincode: str | None = Field(None, min_length=6, max_length=6)
    is_primary: bool | None = None


# ─── KYC ───────────────────────────────────────────────────

class KycDocumentResponse(BaseModel):
    """KYC document response — NEVER exposes raw document number."""
    id: uuid.UUID
    user_id: uuid.UUID
    document_type: str
    document_number_masked: str  # e.g., "XXXX XXXX 1234"
    file_key: str | None = None
    verification_status: str
    verified_at: datetime | None = None
    rejection_reason: str | None = None
    created_at: datetime
    model_config = {"from_attributes": True}


class SubmitKycRequest(BaseModel):
    """Submit KYC document request."""
    document_type: str = Field(..., pattern="^(AADHAAR|PAN|PASSPORT|VOTER_ID|DRIVING_LICENSE)$")
    document_number: str = Field(..., min_length=5, max_length=20)
    file_key: str | None = Field(None, max_length=512, description="S3 key of uploaded document image")
