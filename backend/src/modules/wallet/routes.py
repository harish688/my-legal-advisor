"""Wallet module — balance, transactions, top-up."""
import uuid
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field
from sqlalchemy import DateTime, Numeric, String, Text, func, select, update
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, Depends, Query
from src.core.base_entity import Base
from src.core.auth_middleware import CurrentUser, get_current_user
from src.core.exceptions import ValidationException
from src.core.response import success_response
from src.db.session import get_db


class Wallet(Base):
    __tablename__ = "wallets"
    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), unique=True, nullable=False, index=True)
    balance: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="INR")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class WalletTransaction(Base):
    __tablename__ = "wallet_transactions"
    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    wallet_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False, index=True)
    type: Mapped[str] = mapped_column(String(20), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    balance_after: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    description: Mapped[str | None] = mapped_column(String(500))
    reference_id: Mapped[str | None] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


# ─── Schemas ───
class WalletResponse(BaseModel):
    balance: Decimal; currency: str
    model_config = {"from_attributes": True}

class WalletTxnResponse(BaseModel):
    id: uuid.UUID; type: str; amount: Decimal; balance_after: Decimal
    description: str | None = None; created_at: datetime
    model_config = {"from_attributes": True}


# ─── Routes ───
router = APIRouter()

@router.get("")
async def get_wallet(user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    stmt = select(Wallet).where(Wallet.user_id == user.user_id)
    wallet = (await db.execute(stmt)).scalar_one_or_none()
    if not wallet:
        wallet = Wallet(user_id=user.user_id)
        db.add(wallet); await db.flush(); await db.refresh(wallet)
    return success_response(data=WalletResponse.model_validate(wallet).model_dump())

@router.get("/transactions")
async def wallet_transactions(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    wallet_stmt = select(Wallet).where(Wallet.user_id == user.user_id)
    wallet = (await db.execute(wallet_stmt)).scalar_one_or_none()
    if not wallet:
        return success_response(data=[], meta={"total": 0})
    stmt = select(WalletTransaction).where(WalletTransaction.wallet_id == wallet.id).order_by(WalletTransaction.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    items = list((await db.execute(stmt)).scalars().all())
    return success_response(data=[WalletTxnResponse.model_validate(t).model_dump() for t in items])
