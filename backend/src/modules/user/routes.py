"""User routes — profile, address, and KYC endpoints."""
import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.auth_middleware import CurrentUser, get_current_user
from src.core.response import success_response
from src.db.session import get_db
from src.modules.user.schema import (
    CreateAddressRequest, SubmitKycRequest, UpdateAddressRequest, UpdateProfileRequest,
)
from src.modules.user.service import UserService

router = APIRouter()


# ─── Profile ───────────────────────────────────────────────

@router.get("/profile")
async def get_profile(
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get current user's extended profile."""
    service = UserService(db)
    result = await service.get_profile(user.user_id)
    return success_response(data=result.model_dump())


@router.put("/profile")
async def update_profile(
    body: UpdateProfileRequest,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update current user's extended profile."""
    service = UserService(db)
    result = await service.update_profile(user.user_id, body)
    return success_response(data=result.model_dump())


# ─── Addresses ─────────────────────────────────────────────

@router.get("/addresses")
async def list_addresses(
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all addresses for the current user."""
    service = UserService(db)
    results = await service.list_addresses(user.user_id)
    return success_response(data=[r.model_dump() for r in results])


@router.post("/addresses", status_code=201)
async def create_address(
    body: CreateAddressRequest,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Add a new address."""
    service = UserService(db)
    result = await service.create_address(user.user_id, body)
    return success_response(data=result.model_dump(), status_code=201)


@router.patch("/addresses/{address_id}")
async def update_address(
    address_id: uuid.UUID,
    body: UpdateAddressRequest,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update an existing address."""
    service = UserService(db)
    result = await service.update_address(user.user_id, address_id, body)
    return success_response(data=result.model_dump())


@router.delete("/addresses/{address_id}", status_code=204)
async def delete_address(
    address_id: uuid.UUID,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete an address."""
    service = UserService(db)
    await service.delete_address(user.user_id, address_id)


# ─── KYC ───────────────────────────────────────────────────

@router.get("/kyc")
async def list_kyc_documents(
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all KYC documents for the current user."""
    service = UserService(db)
    results = await service.list_kyc_documents(user.user_id)
    return success_response(data=[r.model_dump() for r in results])


@router.post("/kyc", status_code=201)
async def submit_kyc(
    body: SubmitKycRequest,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Submit a KYC document for verification."""
    service = UserService(db)
    result = await service.submit_kyc(user.user_id, body)
    return success_response(data=result.model_dump(), status_code=201)
