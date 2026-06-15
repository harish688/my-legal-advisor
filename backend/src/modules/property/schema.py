"""Property schemas — Pydantic validation for properties and documents."""
import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class CreatePropertyRequest(BaseModel):
    """Create a new property."""
    name: str = Field(..., min_length=3, max_length=255)
    property_type: str = Field(..., pattern="^(RESIDENTIAL_APARTMENT|INDEPENDENT_HOUSE|VILLA|PLOT|COMMERCIAL_OFFICE|COMMERCIAL_SHOP|AGRICULTURAL_LAND|INDUSTRIAL)$")
    address_line1: str = Field(..., min_length=5, max_length=500)
    address_line2: str | None = Field(None, max_length=500)
    landmark: str | None = Field(None, max_length=255)
    city: str = Field(..., min_length=2, max_length=100)
    district: str | None = Field(None, max_length=100)
    state: str = Field(..., min_length=2, max_length=100)
    pincode: str = Field(..., min_length=6, max_length=6)
    survey_number: str | None = Field(None, max_length=100)
    plot_number: str | None = Field(None, max_length=100)
    ward_number: str | None = Field(None, max_length=50)
    village: str | None = Field(None, max_length=100)
    taluk: str | None = Field(None, max_length=100)
    latitude: Decimal | None = Field(None, ge=-90, le=90)
    longitude: Decimal | None = Field(None, ge=-180, le=180)
    area_sqft: Decimal | None = Field(None, gt=0)
    built_up_area_sqft: Decimal | None = Field(None, gt=0)
    carpet_area_sqft: Decimal | None = Field(None, gt=0)
    year_built: int | None = Field(None, ge=1800, le=2030)
    num_floors: int | None = Field(None, ge=0, le=200)
    floor_number: int | None = Field(None, ge=-5, le=200)
    num_bedrooms: int | None = Field(None, ge=0, le=50)
    estimated_value: Decimal | None = Field(None, gt=0)

    @field_validator("pincode")
    @classmethod
    def validate_pincode(cls, v: str) -> str:
        if not v.isdigit() or len(v) != 6:
            raise ValueError("Pincode must be exactly 6 digits")
        return v


class UpdatePropertyRequest(BaseModel):
    """Update an existing property."""
    name: str | None = Field(None, min_length=3, max_length=255)
    address_line1: str | None = Field(None, min_length=5, max_length=500)
    address_line2: str | None = Field(None, max_length=500)
    landmark: str | None = Field(None, max_length=255)
    city: str | None = Field(None, min_length=2, max_length=100)
    state: str | None = Field(None, min_length=2, max_length=100)
    pincode: str | None = Field(None, min_length=6, max_length=6)
    survey_number: str | None = Field(None, max_length=100)
    plot_number: str | None = Field(None, max_length=100)
    latitude: Decimal | None = None
    longitude: Decimal | None = None
    area_sqft: Decimal | None = Field(None, gt=0)
    built_up_area_sqft: Decimal | None = Field(None, gt=0)
    carpet_area_sqft: Decimal | None = Field(None, gt=0)
    year_built: int | None = Field(None, ge=1800, le=2030)
    num_floors: int | None = Field(None, ge=0, le=200)
    floor_number: int | None = Field(None, ge=-5, le=200)
    num_bedrooms: int | None = Field(None, ge=0, le=50)
    estimated_value: Decimal | None = Field(None, gt=0)


class PropertyResponse(BaseModel):
    """Property response."""
    id: uuid.UUID
    user_id: uuid.UUID
    name: str
    property_type: str
    address_line1: str
    address_line2: str | None = None
    landmark: str | None = None
    city: str
    district: str | None = None
    state: str
    pincode: str
    survey_number: str | None = None
    plot_number: str | None = None
    ward_number: str | None = None
    village: str | None = None
    taluk: str | None = None
    latitude: Decimal | None = None
    longitude: Decimal | None = None
    area_sqft: Decimal | None = None
    built_up_area_sqft: Decimal | None = None
    carpet_area_sqft: Decimal | None = None
    year_built: int | None = None
    num_floors: int | None = None
    floor_number: int | None = None
    num_bedrooms: int | None = None
    estimated_value: Decimal | None = None
    health_score: int | None = None
    status: str
    created_at: datetime
    updated_at: datetime
    model_config = {"from_attributes": True}


class PropertyListResponse(BaseModel):
    """Paginated property list."""
    items: list[PropertyResponse]
    meta: dict


# ─── Document Schemas ──────────────────────────────────────

class PropertyDocumentResponse(BaseModel):
    """Property document response."""
    id: uuid.UUID
    property_id: uuid.UUID
    document_type: str
    file_name: str
    file_size_bytes: int
    mime_type: str
    ocr_status: str
    ocr_confidence: Decimal | None = None
    ai_classification: str | None = None
    language: str
    page_count: int
    is_verified: bool
    uploaded_by: uuid.UUID
    created_at: datetime
    model_config = {"from_attributes": True}


class UploadDocumentRequest(BaseModel):
    """Upload a document to a property."""
    document_type: str = Field(..., pattern="^(SALE_DEED|TITLE_DEED|ENCUMBRANCE_CERTIFICATE|TAX_RECEIPT|MUTATION_RECORD|KHATA_CERTIFICATE|OCCUPANCY_CERTIFICATE|BUILDING_PLAN|RERA_CERTIFICATE|POWER_OF_ATTORNEY|WILL|PARTITION_DEED|GIFT_DEED|RELEASE_DEED|OTHER)$")
    file_key: str = Field(..., max_length=512, description="S3 key from presigned upload")
    file_name: str = Field(..., max_length=255)
    file_size_bytes: int = Field(..., gt=0, le=10_485_760)
    mime_type: str = Field(..., pattern="^(application/pdf|image/jpeg|image/png|image/webp)$")
    page_count: int = Field(default=1, ge=1, le=500)
