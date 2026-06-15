"""Base service — business logic layer.

All module services extend this. Services own business logic, not controllers.
"""
import uuid
from typing import Any, Generic, TypeVar

from src.core.base_repository import BaseRepository
from src.core.exceptions import NotFoundException

ModelType = TypeVar("ModelType")


class BaseService(Generic[ModelType]):
    """Base service providing common operations via repository pattern."""

    entity_name: str = "Entity"

    def __init__(self, repository: BaseRepository[ModelType]) -> None:
        self.repository = repository

    async def get_or_throw(self, entity_id: uuid.UUID) -> ModelType:
        """Get entity by ID or raise NotFoundException."""
        entity = await self.repository.find_by_id(entity_id)
        if entity is None:
            raise NotFoundException(
                f"{self.entity_name} with id '{entity_id}' not found"
            )
        return entity

    async def get_by_id(self, entity_id: uuid.UUID) -> ModelType | None:
        """Get entity by ID. Returns None if not found."""
        return await self.repository.find_by_id(entity_id)

    async def get_paginated(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        filters: list[Any] | None = None,
        order_by: Any | None = None,
    ) -> dict:
        """Get paginated list with meta. Returns standard envelope."""
        items, total = await self.repository.find_all(
            page=page,
            page_size=page_size,
            filters=filters,
            order_by=order_by,
        )
        total_pages = (total + page_size - 1) // page_size

        return {
            "items": items,
            "meta": {
                "page": page,
                "page_size": page_size,
                "total": total,
                "total_pages": total_pages,
            },
        }

    async def delete(self, entity_id: uuid.UUID) -> bool:
        """Soft delete entity."""
        await self.get_or_throw(entity_id)
        return await self.repository.soft_delete(entity_id)
