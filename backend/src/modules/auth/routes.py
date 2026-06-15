"""Auth routes — API endpoints for authentication.

Controllers are thin (≤10 lines). All business logic in AuthService.
"""
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.auth_middleware import CurrentUser, get_current_user
from src.core.response import success_response
from src.db.session import get_db
from src.modules.auth.schema import (
    RefreshTokenRequest,
    SendOtpRequest,
    UpdateProfileRequest,
    UserResponse,
    VerifyOtpRequest,
)
from src.modules.auth.service import AuthService

router = APIRouter()


@router.post("/send-otp")
async def send_otp(
    body: SendOtpRequest,
    db: AsyncSession = Depends(get_db),
):
    """Send OTP to phone number for login/signup."""
    service = AuthService(db)
    result = await service.send_otp(body.phone, body.purpose)
    return success_response(data=result.model_dump())


@router.post("/verify-otp")
async def verify_otp(
    body: VerifyOtpRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Verify OTP and receive JWT tokens. Auto-creates user if new."""
    service = AuthService(db)
    ip = request.client.host if request.client else None
    result = await service.verify_otp(
        phone=body.phone,
        otp=body.otp,
        device_info=body.device_info,
        ip_address=ip,
    )
    return success_response(data=result.model_dump(), status_code=200)


@router.post("/refresh")
async def refresh_token(
    body: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db),
):
    """Refresh access token using a valid refresh token."""
    service = AuthService(db)
    result = await service.refresh_tokens(body.refresh_token)
    return success_response(data=result.model_dump())


@router.post("/logout")
async def logout(
    body: RefreshTokenRequest,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Logout — invalidate the current session."""
    service = AuthService(db)
    await service.logout(user.user_id, body.refresh_token)
    return success_response(data={"message": "Logged out successfully"})


@router.post("/logout-all")
async def logout_all(
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Logout from all devices."""
    service = AuthService(db)
    await service.logout_all(user.user_id)
    return success_response(
        data={"message": "Logged out from all devices"}
    )


@router.get("/me")
async def get_me(
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get current authenticated user profile."""
    service = AuthService(db)
    current_user = await service.get_current_user(user.user_id)
    return success_response(
        data=UserResponse.model_validate(current_user).model_dump()
    )


@router.patch("/profile")
async def update_profile(
    body: UpdateProfileRequest,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update current user's profile."""
    service = AuthService(db)
    updated = await service.update_profile(
        user.user_id, body.model_dump(exclude_unset=True)
    )
    return success_response(
        data=UserResponse.model_validate(updated).model_dump()
    )
