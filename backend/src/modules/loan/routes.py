"""Loan routes."""
import uuid
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from src.core.auth_middleware import CurrentUser, get_current_user
from src.core.response import success_response
from src.db.session import get_db
from src.modules.loan.schema import AcceptOfferRequest, CreateLoanRequest, UpdateLoanRequest
from src.modules.loan.service import LoanService

router = APIRouter()


@router.get("")
async def list_loans(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), status: str | None = None, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = LoanService(db)
    result = await svc.list_loans(user.user_id, page=page, page_size=page_size, status=status)
    return success_response(data=result["items"], meta=result["meta"])


@router.get("/banks")
async def list_banks(user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = LoanService(db)
    banks = await svc.list_banks()
    return success_response(data=[b.model_dump() for b in banks])


@router.get("/{loan_id}")
async def get_loan(loan_id: uuid.UUID, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = LoanService(db)
    result = await svc.get_loan(loan_id, user.user_id)
    return success_response(data=result.model_dump())


@router.post("", status_code=201)
async def create_loan(body: CreateLoanRequest, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = LoanService(db)
    result = await svc.create_loan(user.user_id, body)
    return success_response(data=result.model_dump(), status_code=201)


@router.patch("/{loan_id}")
async def update_loan(loan_id: uuid.UUID, body: UpdateLoanRequest, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = LoanService(db)
    result = await svc.update_loan(loan_id, user.user_id, body)
    return success_response(data=result.model_dump())


@router.post("/{loan_id}/submit")
async def submit_loan(loan_id: uuid.UUID, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = LoanService(db)
    result = await svc.submit_loan(loan_id, user.user_id)
    return success_response(data=result.model_dump())


@router.get("/{loan_id}/offers")
async def get_offers(loan_id: uuid.UUID, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = LoanService(db)
    offers = await svc.get_offers(loan_id, user.user_id)
    return success_response(data=[o.model_dump() for o in offers])


@router.post("/{loan_id}/offers/accept")
async def accept_offer(loan_id: uuid.UUID, body: AcceptOfferRequest, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = LoanService(db)
    result = await svc.accept_offer(loan_id, user.user_id, body.offer_id)
    return success_response(data=result.model_dump())
