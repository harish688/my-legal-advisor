"""Loan service."""
import uuid
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from src.core.exceptions import NotFoundException, ValidationException
from src.core.logger import logger
from src.modules.loan.model import LoanApplication
from src.modules.loan.repository import BankOfferRepository, BankPartnerRepository, LoanRepository
from src.modules.loan.schema import *


class LoanService:
    def __init__(self, db: AsyncSession) -> None:
        self.loan_repo = LoanRepository(db)
        self.offer_repo = BankOfferRepository(db)
        self.bank_repo = BankPartnerRepository(db)
        self.db = db

    async def list_loans(self, user_id: uuid.UUID, *, page: int = 1, page_size: int = 20, status: str | None = None) -> dict:
        items, total = await self.loan_repo.find_by_user(user_id, page=page, page_size=page_size, status=status)
        return {"items": [LoanResponse.model_validate(i).model_dump() for i in items], "meta": {"page": page, "page_size": page_size, "total": total, "total_pages": (total + page_size - 1) // page_size}}

    async def get_loan(self, loan_id: uuid.UUID, user_id: uuid.UUID) -> LoanResponse:
        loan = await self.loan_repo.find_by_id_and_user(loan_id, user_id)
        if loan is None:
            raise NotFoundException(f"Loan application '{loan_id}' not found")
        return LoanResponse.model_validate(loan)

    async def create_loan(self, user_id: uuid.UUID, data: CreateLoanRequest) -> LoanResponse:
        loan = LoanApplication(user_id=user_id, **data.model_dump())
        loan = await self.loan_repo.create(loan)
        logger.info("Loan application created", loan_id=str(loan.id), loan_type=data.loan_type)
        return LoanResponse.model_validate(loan)

    async def update_loan(self, loan_id: uuid.UUID, user_id: uuid.UUID, data: UpdateLoanRequest) -> LoanResponse:
        loan = await self.loan_repo.find_by_id_and_user(loan_id, user_id)
        if loan is None:
            raise NotFoundException(f"Loan application '{loan_id}' not found")
        if loan.status not in ("DRAFT", "SUBMITTED"):
            raise ValidationException(f"Cannot update loan in '{loan.status}' status")
        update_data = data.model_dump(exclude_unset=True)
        if update_data:
            updated = await self.loan_repo.update_by_id(loan_id, update_data)
        else:
            updated = loan
        return LoanResponse.model_validate(updated)

    async def submit_loan(self, loan_id: uuid.UUID, user_id: uuid.UUID) -> LoanResponse:
        loan = await self.loan_repo.find_by_id_and_user(loan_id, user_id)
        if loan is None:
            raise NotFoundException(f"Loan application '{loan_id}' not found")
        if loan.status != "DRAFT":
            raise ValidationException("Loan can only be submitted from DRAFT status")
        updated = await self.loan_repo.update_by_id(loan_id, {"status": "SUBMITTED"})
        return LoanResponse.model_validate(updated)

    async def get_offers(self, loan_id: uuid.UUID, user_id: uuid.UUID) -> list[BankOfferResponse]:
        loan = await self.loan_repo.find_by_id_and_user(loan_id, user_id)
        if loan is None:
            raise NotFoundException(f"Loan application '{loan_id}' not found")
        offers = await self.offer_repo.find_by_loan(loan_id)
        return [BankOfferResponse.model_validate(o) for o in offers]

    async def accept_offer(self, loan_id: uuid.UUID, user_id: uuid.UUID, offer_id: uuid.UUID) -> BankOfferResponse:
        loan = await self.loan_repo.find_by_id_and_user(loan_id, user_id)
        if loan is None:
            raise NotFoundException(f"Loan application '{loan_id}' not found")
        offer = await self.offer_repo.find_by_id(offer_id)
        if offer is None or offer.loan_application_id != loan_id:
            raise NotFoundException(f"Offer '{offer_id}' not found")
        if offer.status != "APPROVED":
            raise ValidationException(f"Cannot accept offer in '{offer.status}' status")
        await self.offer_repo.update_status(offer_id, {"status": "ACCEPTED", "user_accepted_at": datetime.now(timezone.utc)})
        await self.loan_repo.update_by_id(loan_id, {"status": "SANCTIONED"})
        offer.status = "ACCEPTED"
        return BankOfferResponse.model_validate(offer)

    async def list_banks(self) -> list[BankPartnerResponse]:
        banks = await self.bank_repo.find_active()
        return [BankPartnerResponse.model_validate(b) for b in banks]
