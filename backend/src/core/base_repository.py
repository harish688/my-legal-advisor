"""Base repository — generic CRUD operations.

All module repositories extend this. Never write raw queries in services.
"""
import uuid
from typing import Any, Generic, TypeVar

from sqlalchemy import Select, delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.base_entity import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """Generic async repository with CRUD + pagination + soft delete."""

    def __init__(self, model: type[ModelType], db: AsyncSession) -> None:
        self.model = model
        self.db = db

    async def find_by_id(self, entity_id: uuid.UUID) -> ModelType | None:
        """Find entity by ID, excluding soft-deleted."""
        stmt = select(self.model).where(
            self.model.id == entity_id,
            self.model.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def find_all(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        filters: list[Any] | None = None,
        order_by: Any | None = None,
    ) -> tuple[list[ModelType], int]:
        """Find all entities with pagination. Returns (items, total_count)."""
        base_query = select(self.model).where(
            self.model.deleted_at.is_(None),
        )

        if filters:
            for f in filters:
                base_query = base_query.where(f)

        # Count total
        count_query = select(func.count()).select_from(base_query.subquery())
        total = (await self.db.execute(count_query)).scalar_one()

        # Apply ordering
        if order_by is not None:
            base_query = base_query.order_by(order_by)
        else:
            base_query = base_query.order_by(self.model.created_at.desc())

        # Apply pagination
        offset = (page - 1) * page_size
        base_query = base_query.offset(offset).limit(page_size)

        result = await self.db.execute(base_query)
        items = list(result.scalars().all())

        return items, total

    async def create(self, entity: ModelType) -> ModelType:
        """Create a new entity."""
        self.db.add(entity)
        await self.db.flush()
        await self.db.refresh(entity)
        return entity

    async def update_by_id(
        self, entity_id: uuid.UUID, values: dict[str, Any]
    ) -> ModelType | None:
        """Update entity by ID. Returns updated entity or None."""
        stmt = (
            update(self.model)
            .where(
                self.model.id == entity_id,
                self.model.deleted_at.is_(None),
            )
            .values(**values)
            .returning(self.model)
        )
        result = await self.db.execute(stmt)
        await self.db.flush()
        return result.scalar_one_or_none()

    async def soft_delete(self, entity_id: uuid.UUID) -> bool:
        """Soft delete by setting deleted_at timestamp."""
        stmt = (
            update(self.model)
            .where(
                self.model.id == entity_id,
                self.model.deleted_at.is_(None),
            )
            .values(deleted_at=func.now())
        )
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    async def hard_delete(self, entity_id: uuid.UUID) -> bool:
        """Permanently delete entity. Use sparingly."""
        stmt = delete(self.model).where(self.model.id == entity_id)
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    async def exists(self, entity_id: uuid.UUID) -> bool:
        """Check if entity exists (non-deleted)."""
        stmt = (
            select(func.count())
            .select_from(self.model)
            .where(
                self.model.id == entity_id,
                self.model.deleted_at.is_(None),
            )
        )
        count = (await self.db.execute(stmt)).scalar_one()
        return count > 0

    async def count(self, filters: list[Any] | None = None) -> int:
        """Count entities matching filters."""
        stmt = select(func.count()).select_from(self.model).where(
            self.model.deleted_at.is_(None),
        )
        if filters:
            for f in filters:
                stmt = stmt.where(f)
        return (await self.db.execute(stmt)).scalar_one()
