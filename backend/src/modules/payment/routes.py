"""Payment routes."""
import uuid
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from src.core.auth_middleware import CurrentUser, get_current_user
from src.core.response import success_response
from src.db.session import get_db
from src.modules.payment.schema import CreatePaymentOrderRequest, VerifyPaymentRequest
from src.modules.payment.service import PaymentService

router = APIRouter()


@router.post("/orders", status_code=201)
async def create_order(body: CreatePaymentOrderRequest, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = PaymentService(db)
    result = await svc.create_order(user.user_id, body)
    return success_response(data=result.model_dump(), status_code=201)


@router.post("/verify")
async def verify_payment(body: VerifyPaymentRequest, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = PaymentService(db)
    result = await svc.verify_payment(user.user_id, body)
    return success_response(data=result.model_dump())


@router.get("/history")
async def payment_history(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = PaymentService(db)
    results = await svc.list_payments(user.user_id, page=page, page_size=page_size)
    return success_response(data=[r.model_dump() for r in results])


@router.get("/orders/{order_id}")
async def get_payment(order_id: uuid.UUID, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = PaymentService(db)
    result = await svc.get_payment(order_id, user.user_id)
    return success_response(data=result.model_dump())
