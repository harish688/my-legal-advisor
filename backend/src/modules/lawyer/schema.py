"""Lawyer schemas."""
import uuid
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field


class LawyerProfileResponse(BaseModel):
    id: uuid.UUID; user_id: uuid.UUID; bar_council_number: str; bar_council_state: str | None = None
    license_verified: bool; bio: str | None = None; experience_years: int | None = None
    hourly_rate: Decimal | None = None; per_verification_rate: Decimal | None = None
    avg_rating: Decimal; total_reviews: int; total_verifications: int; is_available: bool
    cities_served: list; languages: list; created_at: datetime
    model_config = {"from_attributes": True}


class RegisterLawyerRequest(BaseModel):
    bar_council_number: str = Field(..., min_length=5, max_length=50)
    bar_council_state: str = Field(..., max_length=100)
    bio: str | None = Field(None, max_length=2000)
    experience_years: int = Field(..., ge=0, le=60)
    hourly_rate: Decimal | None = Field(None, gt=0)
    per_verification_rate: Decimal | None = Field(None, gt=0)
    cities_served: list[str] = Field(..., min_length=1)
    languages: list[str] = Field(default=["English"])
    license_file_key: str | None = Field(None, max_length=512)


class UpdateLawyerRequest(BaseModel):
    bio: str | None = Field(None, max_length=2000)
    hourly_rate: Decimal | None = Field(None, gt=0)
    per_verification_rate: Decimal | None = Field(None, gt=0)
    cities_served: list[str] | None = None
    languages: list[str] | None = None
    is_available: bool | None = None


class ReviewResponse(BaseModel):
    id: uuid.UUID; lawyer_id: uuid.UUID; reviewer_id: uuid.UUID; rating: int
    title: str | None = None; review_text: str | None = None; is_verified_purchase: bool
    created_at: datetime
    model_config = {"from_attributes": True}


class CreateReviewRequest(BaseModel):
    lawyer_id: uuid.UUID
    verification_id: uuid.UUID | None = None
    consultation_id: uuid.UUID | None = None
    rating: int = Field(..., ge=1, le=5)
    title: str | None = Field(None, max_length=255)
    review_text: str | None = Field(None, max_length=2000)


class LawyerSearchParams(BaseModel):
    city: str | None = None
    min_rating: float | None = Field(None, ge=0, le=5)
    specialization: str | None = None
    available_only: bool = True
    page: int = 1
    page_size: int = 20
