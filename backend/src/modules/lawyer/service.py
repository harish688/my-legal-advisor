"""Lawyer service."""
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from src.core.exceptions import ConflictException, NotFoundException
from src.core.logger import logger
from src.modules.lawyer.model import LawyerProfile, LawyerReview
from src.modules.lawyer.repository import LawyerProfileRepository, LawyerReviewRepository
from src.modules.lawyer.schema import *


class LawyerService:
    def __init__(self, db: AsyncSession) -> None:
        self.profile_repo = LawyerProfileRepository(db)
        self.review_repo = LawyerReviewRepository(db)
        self.db = db

    async def search_lawyers(self, params: LawyerSearchParams) -> dict:
        items, total = await self.profile_repo.search(city=params.city, min_rating=params.min_rating, available_only=params.available_only, page=params.page, page_size=params.page_size)
        total_pages = (total + params.page_size - 1) // params.page_size
        return {
            "items": [LawyerProfileResponse.model_validate(i).model_dump() for i in items],
            "meta": {"page": params.page, "page_size": params.page_size, "total": total, "total_pages": total_pages},
        }

    async def get_profile(self, user_id: uuid.UUID) -> LawyerProfileResponse:
        profile = await self.profile_repo.find_by_user_id(user_id)
        if profile is None:
            raise NotFoundException("Lawyer profile not found")
        return LawyerProfileResponse.model_validate(profile)

    async def register(self, user_id: uuid.UUID, data: RegisterLawyerRequest) -> LawyerProfileResponse:
        existing = await self.profile_repo.find_by_user_id(user_id)
        if existing:
            raise ConflictException("Lawyer profile already exists")
        profile = LawyerProfile(user_id=user_id, **data.model_dump())
        profile = await self.profile_repo.create(profile)
        logger.info("Lawyer registered", user_id=str(user_id), bar=data.bar_council_number)
        return LawyerProfileResponse.model_validate(profile)

    async def update_profile(self, user_id: uuid.UUID, data: UpdateLawyerRequest) -> LawyerProfileResponse:
        update_data = data.model_dump(exclude_unset=True)
        if not update_data:
            return await self.get_profile(user_id)
        updated = await self.profile_repo.update_by_user_id(user_id, update_data)
        if updated is None:
            raise NotFoundException("Lawyer profile not found")
        return LawyerProfileResponse.model_validate(updated)

    async def get_reviews(self, lawyer_id: uuid.UUID, *, page: int = 1, page_size: int = 20) -> dict:
        items, total = await self.review_repo.find_by_lawyer(lawyer_id, page=page, page_size=page_size)
        total_pages = (total + page_size - 1) // page_size
        return {
            "items": [ReviewResponse.model_validate(r).model_dump() for r in items],
            "meta": {"page": page, "page_size": page_size, "total": total, "total_pages": total_pages},
        }

    async def create_review(self, reviewer_id: uuid.UUID, data: CreateReviewRequest) -> ReviewResponse:
        review = LawyerReview(lawyer_id=data.lawyer_id, reviewer_id=reviewer_id, verification_id=data.verification_id, consultation_id=data.consultation_id, rating=data.rating, title=data.title, review_text=data.review_text, is_verified_purchase=data.verification_id is not None)
        review = await self.review_repo.create(review)
        await self.profile_repo.update_rating(data.lawyer_id)
        return ReviewResponse.model_validate(review)
