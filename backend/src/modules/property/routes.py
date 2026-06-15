"""Property routes — CRUD + document management endpoints."""
import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.auth_middleware import CurrentUser, get_current_user
from src.core.response import success_response
from src.db.session import get_db
from src.modules.property.schema import (
    CreatePropertyRequest, UpdatePropertyRequest, UploadDocumentRequest,
)
from src.modules.property.service import PropertyService

router = APIRouter()


# ─── Properties CRUD ──────────────────────────────────────

@router.get("")
async def list_properties(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    city: str | None = Query(None),
    property_type: str | None = Query(None),
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List current user's properties with pagination and filters."""
    service = PropertyService(db)
    result = await service.list_properties(
        user.user_id, page=page, page_size=page_size,
        city=city, property_type=property_type,
    )
    return success_response(data=result["items"], meta=result["meta"])


@router.get("/{property_id}")
async def get_property(
    property_id: uuid.UUID,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a single property by ID."""
    service = PropertyService(db)
    result = await service.get_property(property_id, user.user_id)
    return success_response(data=result.model_dump())


@router.post("", status_code=201)
async def create_property(
    body: CreatePropertyRequest,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new property."""
    service = PropertyService(db)
    result = await service.create_property(user.user_id, body)
    return success_response(data=result.model_dump(), status_code=201)


@router.patch("/{property_id}")
async def update_property(
    property_id: uuid.UUID,
    body: UpdatePropertyRequest,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update an existing property."""
    service = PropertyService(db)
    result = await service.update_property(property_id, user.user_id, body)
    return success_response(data=result.model_dump())


@router.delete("/{property_id}", status_code=204)
async def delete_property(
    property_id: uuid.UUID,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Soft delete a property."""
    service = PropertyService(db)
    await service.delete_property(property_id, user.user_id)


# ─── Documents ─────────────────────────────────────────────

@router.get("/{property_id}/documents")
async def list_documents(
    property_id: uuid.UUID,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all documents for a property."""
    service = PropertyService(db)
    results = await service.list_documents(property_id, user.user_id)
    return success_response(data=[r.model_dump() for r in results])


@router.post("/{property_id}/documents", status_code=201)
async def upload_document(
    property_id: uuid.UUID,
    body: UploadDocumentRequest,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Record a document upload (file sent via presigned URL)."""
    service = PropertyService(db)
    result = await service.upload_document(property_id, user.user_id, body)
    return success_response(data=result.model_dump(), status_code=201)


@router.delete("/{property_id}/documents/{doc_id}", status_code=204)
async def delete_document(
    property_id: uuid.UUID,
    doc_id: uuid.UUID,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a document."""
    service = PropertyService(db)
    await service.delete_document(doc_id, property_id, user.user_id)


@router.post("/{property_id}/documents/presign")
async def get_presigned_url(
    property_id: uuid.UUID,
    file_name: str = Query(...),
    content_type: str = Query(...),
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a presigned S3 URL for client-side document upload."""
    service = PropertyService(db)
    result = await service.get_presigned_upload_url(
        property_id, user.user_id, file_name, content_type,
    )
    return success_response(data=result)
