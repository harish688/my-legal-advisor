"""User repository — DB operations for profiles, addresses, KYC."""
import uuid
from typing import Any

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.user.model import UserAddress, UserKycDocument, UserProfile


class ProfileRepository:
    """Repository for UserProfile."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def find_by_user_id(self, user_id: uuid.UUID) -> UserProfile | None:
        stmt = select(UserProfile).where(UserProfile.user_id == user_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, profile: UserProfile) -> UserProfile:
        self.db.add(profile)
        await self.db.flush()
        await self.db.refresh(profile)
        return profile

    async def update_by_user_id(self, user_id: uuid.UUID, values: dict[str, Any]) -> UserProfile | None:
        stmt = update(UserProfile).where(UserProfile.user_id == user_id).values(**values).returning(UserProfile)
        result = await self.db.execute(stmt)
        await self.db.flush()
        return result.scalar_one_or_none()


class AddressRepository:
    """Repository for UserAddress."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def find_by_user_id(self, user_id: uuid.UUID) -> list[UserAddress]:
        stmt = select(UserAddress).where(UserAddress.user_id == user_id).order_by(UserAddress.is_primary.desc(), UserAddress.created_at.desc())
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def find_by_id(self, address_id: uuid.UUID, user_id: uuid.UUID) -> UserAddress | None:
        stmt = select(UserAddress).where(UserAddress.id == address_id, UserAddress.user_id == user_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, address: UserAddress) -> UserAddress:
        self.db.add(address)
        await self.db.flush()
        await self.db.refresh(address)
        return address

    async def update_by_id(self, address_id: uuid.UUID, user_id: uuid.UUID, values: dict) -> UserAddress | None:
        stmt = update(UserAddress).where(UserAddress.id == address_id, UserAddress.user_id == user_id).values(**values).returning(UserAddress)
        result = await self.db.execute(stmt)
        await self.db.flush()
        return result.scalar_one_or_none()

    async def delete(self, address_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        from sqlalchemy import delete as sa_delete
        stmt = sa_delete(UserAddress).where(UserAddress.id == address_id, UserAddress.user_id == user_id)
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    async def clear_primary(self, user_id: uuid.UUID) -> None:
        """Unset primary flag on all addresses for a user."""
        stmt = update(UserAddress).where(UserAddress.user_id == user_id, UserAddress.is_primary.is_(True)).values(is_primary=False)
        await self.db.execute(stmt)


class KycRepository:
    """Repository for UserKycDocument."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def find_by_user_id(self, user_id: uuid.UUID) -> list[UserKycDocument]:
        stmt = select(UserKycDocument).where(UserKycDocument.user_id == user_id).order_by(UserKycDocument.created_at.desc())
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def find_by_user_and_type(self, user_id: uuid.UUID, doc_type: str) -> UserKycDocument | None:
        stmt = select(UserKycDocument).where(UserKycDocument.user_id == user_id, UserKycDocument.document_type == doc_type)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def find_by_hash(self, doc_hash: str) -> UserKycDocument | None:
        stmt = select(UserKycDocument).where(UserKycDocument.document_number_hash == doc_hash)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, doc: UserKycDocument) -> UserKycDocument:
        self.db.add(doc)
        await self.db.flush()
        await self.db.refresh(doc)
        return doc

    async def update_status(self, doc_id: uuid.UUID, values: dict) -> None:
        stmt = update(UserKycDocument).where(UserKycDocument.id == doc_id).values(**values)
        await self.db.execute(stmt)
