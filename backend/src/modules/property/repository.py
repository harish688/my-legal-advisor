"""Property repository — DB operations for properties and documents."""
import uuid
from typing import Any

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.base_repository import BaseRepository
from src.modules.property.model import Property, PropertyDocument


class PropertyRepository(BaseRepository[Property]):
    """Repository for Property entity."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Property, db)

    async def find_by_user(
        self, user_id: uuid.UUID, *, page: int = 1, page_size: int = 20,
        city: str | None = None, property_type: str | None = None,
    ) -> tuple[list[Property], int]:
        """Find properties by user with optional filters."""
        filters = [Property.user_id == user_id]
        if city:
            filters.append(Property.city.ilike(f"%{city}%"))
        if property_type:
            filters.append(Property.property_type == property_type)
        return await self.find_all(page=page, page_size=page_size, filters=filters)

    async def find_by_id_and_user(self, property_id: uuid.UUID, user_id: uuid.UUID) -> Property | None:
        """Find property owned by specific user."""
        stmt = select(Property).where(
            Property.id == property_id,
            Property.user_id == user_id,
            Property.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()


class PropertyDocumentRepository:
    """Repository for PropertyDocument entity."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def find_by_property(self, property_id: uuid.UUID) -> list[PropertyDocument]:
        stmt = select(PropertyDocument).where(
            PropertyDocument.property_id == property_id,
            PropertyDocument.deleted_at.is_(None),
        ).order_by(PropertyDocument.created_at.desc())
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def find_by_id(self, doc_id: uuid.UUID) -> PropertyDocument | None:
        stmt = select(PropertyDocument).where(
            PropertyDocument.id == doc_id,
            PropertyDocument.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, doc: PropertyDocument) -> PropertyDocument:
        self.db.add(doc)
        await self.db.flush()
        await self.db.refresh(doc)
        return doc

    async def soft_delete(self, doc_id: uuid.UUID) -> bool:
        stmt = update(PropertyDocument).where(
            PropertyDocument.id == doc_id,
            PropertyDocument.deleted_at.is_(None),
        ).values(deleted_at=func.now())
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    async def count_by_property(self, property_id: uuid.UUID) -> int:
        stmt = select(func.count()).select_from(PropertyDocument).where(
            PropertyDocument.property_id == property_id,
            PropertyDocument.deleted_at.is_(None),
        )
        return (await self.db.execute(stmt)).scalar_one()
