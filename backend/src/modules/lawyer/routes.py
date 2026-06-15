"""Lawyer routes."""
import uuid
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from src.core.auth_middleware import CurrentUser, get_current_user, require_roles
from src.core.enums import UserRole
from src.core.response import success_response
from src.db.session import get_db
from src.modules.lawyer.schema import CreateReviewRequest, LawyerSearchParams, RegisterLawyerRequest, UpdateLawyerRequest
from src.modules.lawyer.service import LawyerService

router = APIRouter()


@router.get("/search")
async def search_lawyers(city: str | None = None, min_rating: float | None = Query(None, ge=0, le=5), available_only: bool = True, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = LawyerService(db)
    params = LawyerSearchParams(city=city, min_rating=min_rating, available_only=available_only, page=page, page_size=page_size)
    result = await svc.search_lawyers(params)
    return success_response(data=result["items"], meta=result["meta"])


@router.get("/me")
async def get_my_profile(user: CurrentUser = Depends(require_roles(UserRole.LAWYER)), db: AsyncSession = Depends(get_db)):
    svc = LawyerService(db)
    result = await svc.get_profile(user.user_id)
    return success_response(data=result.model_dump())


@router.post("/register", status_code=201)
async def register_lawyer(body: RegisterLawyerRequest, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = LawyerService(db)
    result = await svc.register(user.user_id, body)
    return success_response(data=result.model_dump(), status_code=201)


@router.patch("/me")
async def update_profile(body: UpdateLawyerRequest, user: CurrentUser = Depends(require_roles(UserRole.LAWYER)), db: AsyncSession = Depends(get_db)):
    svc = LawyerService(db)
    result = await svc.update_profile(user.user_id, body)
    return success_response(data=result.model_dump())


@router.get("/{lawyer_id}/reviews")
async def get_reviews(lawyer_id: uuid.UUID, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = LawyerService(db)
    result = await svc.get_reviews(lawyer_id, page=page, page_size=page_size)
    return success_response(data=result["items"], meta=result["meta"])


@router.post("/reviews", status_code=201)
async def create_review(body: CreateReviewRequest, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = LawyerService(db)
    result = await svc.create_review(user.user_id, body)
    return success_response(data=result.model_dump(), status_code=201)
