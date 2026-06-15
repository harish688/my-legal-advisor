"""Loan repository."""
import uuid
from sqlalchemy import select, update, func
from sqlalchemy.ext.asyncio import AsyncSession
from src.core.base_repository import BaseRepository
from src.modules.loan.model import BankOffer, BankPartner, LoanApplication


class LoanRepository(BaseRepository[LoanApplication]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(LoanApplication, db)

    async def find_by_user(self, user_id: uuid.UUID, *, page: int = 1, page_size: int = 20, status: str | None = None) -> tuple[list[LoanApplication], int]:
        filters = [LoanApplication.user_id == user_id]
        if status:
            filters.append(LoanApplication.status == status)
        return await self.find_all(page=page, page_size=page_size, filters=filters)

    async def find_by_id_and_user(self, loan_id: uuid.UUID, user_id: uuid.UUID) -> LoanApplication | None:
        stmt = select(LoanApplication).where(LoanApplication.id == loan_id, LoanApplication.user_id == user_id, LoanApplication.deleted_at.is_(None))
        return (await self.db.execute(stmt)).scalar_one_or_none()


class BankOfferRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def find_by_loan(self, loan_id: uuid.UUID) -> list[BankOffer]:
        stmt = select(BankOffer).where(BankOffer.loan_application_id == loan_id).order_by(BankOffer.interest_rate)
        return list((await self.db.execute(stmt)).scalars().all())

    async def find_by_id(self, offer_id: uuid.UUID) -> BankOffer | None:
        stmt = select(BankOffer).where(BankOffer.id == offer_id)
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def update_status(self, offer_id: uuid.UUID, values: dict) -> None:
        stmt = update(BankOffer).where(BankOffer.id == offer_id).values(**values)
        await self.db.execute(stmt)


class BankPartnerRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def find_active(self) -> list[BankPartner]:
        stmt = select(BankPartner).where(BankPartner.is_active.is_(True)).order_by(BankPartner.name)
        return list((await self.db.execute(stmt)).scalars().all())
