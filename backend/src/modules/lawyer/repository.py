"""Lawyer repository."""
import uuid
from decimal import Decimal
from sqlalchemy import select, update, func
from sqlalchemy.ext.asyncio import AsyncSession
from src.modules.lawyer.model import LawyerProfile, LawyerReview


class LawyerProfileRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def find_by_user_id(self, user_id: uuid.UUID) -> LawyerProfile | None:
        stmt = select(LawyerProfile).where(LawyerProfile.user_id == user_id)
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def find_by_id(self, profile_id: uuid.UUID) -> LawyerProfile | None:
        stmt = select(LawyerProfile).where(LawyerProfile.id == profile_id)
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def search(self, *, city: str | None = None, min_rating: float | None = None, available_only: bool = True, page: int = 1, page_size: int = 20) -> tuple[list[LawyerProfile], int]:
        stmt = select(LawyerProfile).where(LawyerProfile.license_verified.is_(True))
        if city:
            stmt = stmt.where(LawyerProfile.cities_served.contains([city]))
        if min_rating:
            stmt = stmt.where(LawyerProfile.avg_rating >= Decimal(str(min_rating)))
        if available_only:
            stmt = stmt.where(LawyerProfile.is_available.is_(True))

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await self.db.execute(count_stmt)).scalar_one()

        stmt = stmt.order_by(LawyerProfile.avg_rating.desc()).offset((page - 1) * page_size).limit(page_size)
        items = list((await self.db.execute(stmt)).scalars().all())
        return items, total

    async def create(self, profile: LawyerProfile) -> LawyerProfile:
        self.db.add(profile)
        await self.db.flush()
        await self.db.refresh(profile)
        return profile

    async def update_by_user_id(self, user_id: uuid.UUID, values: dict) -> LawyerProfile | None:
        stmt = update(LawyerProfile).where(LawyerProfile.user_id == user_id).values(**values).returning(LawyerProfile)
        result = await self.db.execute(stmt)
        await self.db.flush()
        return result.scalar_one_or_none()

    async def update_rating(self, lawyer_user_id: uuid.UUID) -> None:
        """Recalculate avg rating from reviews."""
        avg_stmt = select(func.avg(LawyerReview.rating), func.count(LawyerReview.id)).where(LawyerReview.lawyer_id == lawyer_user_id, LawyerReview.is_visible.is_(True))
        result = await self.db.execute(avg_stmt)
        row = result.one()
        avg_rating = row[0] or Decimal("0.00")
        total = row[1] or 0
        await self.db.execute(update(LawyerProfile).where(LawyerProfile.user_id == lawyer_user_id).values(avg_rating=avg_rating, total_reviews=total))


class LawyerReviewRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def find_by_lawyer(self, lawyer_id: uuid.UUID, *, page: int = 1, page_size: int = 20) -> tuple[list[LawyerReview], int]:
        stmt = select(LawyerReview).where(LawyerReview.lawyer_id == lawyer_id, LawyerReview.is_visible.is_(True))
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await self.db.execute(count_stmt)).scalar_one()
        stmt = stmt.order_by(LawyerReview.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
        items = list((await self.db.execute(stmt)).scalars().all())
        return items, total

    async def create(self, review: LawyerReview) -> LawyerReview:
        self.db.add(review)
        await self.db.flush()
        await self.db.refresh(review)
        return review
