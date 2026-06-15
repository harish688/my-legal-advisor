"""Referral module — referral codes, tracking, rewards."""
import uuid
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel
from sqlalchemy import Boolean, DateTime, Integer, Numeric, String, func, select
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, Depends
from src.core.base_entity import Base
from src.core.auth_middleware import CurrentUser, get_current_user
from src.core.response import success_response
from src.db.session import get_db


class ReferralCode(Base):
    __tablename__ = "referral_codes"
    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), unique=True, nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    total_referrals: Mapped[int] = mapped_column(Integer, default=0)
    total_earned: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("0.00"))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class ReferralTracking(Base):
    __tablename__ = "referral_tracking"
    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    referrer_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False, index=True)
    referred_user_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False, unique=True)
    referral_code: Mapped[str] = mapped_column(String(20), nullable=False)
    reward_amount: Mapped[Decimal | None] = mapped_column(Numeric(8, 2))
    reward_status: Mapped[str] = mapped_column(String(20), default="PENDING")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


# ─── Schemas ───
class ReferralResponse(BaseModel):
    code: str; total_referrals: int; total_earned: Decimal
    model_config = {"from_attributes": True}


# ─── Routes ───
router = APIRouter()

@router.get("/my-code")
async def get_referral_code(user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    stmt = select(ReferralCode).where(ReferralCode.user_id == user.user_id)
    ref = (await db.execute(stmt)).scalar_one_or_none()
    if not ref:
        import hashlib
        code = "MLA" + hashlib.md5(str(user.user_id).encode()).hexdigest()[:6].upper()
        ref = ReferralCode(user_id=user.user_id, code=code)
        db.add(ref); await db.flush(); await db.refresh(ref)
    return success_response(data=ReferralResponse.model_validate(ref).model_dump())

@router.get("/history")
async def referral_history(user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    stmt = select(ReferralTracking).where(ReferralTracking.referrer_id == user.user_id).order_by(ReferralTracking.created_at.desc())
    items = list((await db.execute(stmt)).scalars().all())
    return success_response(data=[{"referred_user_id": str(r.referred_user_id), "reward_amount": float(r.reward_amount) if r.reward_amount else None, "reward_status": r.reward_status, "created_at": r.created_at.isoformat()} for r in items])
