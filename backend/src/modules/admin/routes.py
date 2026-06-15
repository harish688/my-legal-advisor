"""Admin routes — dashboard stats, user management, system controls."""
import uuid
from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from src.core.auth_middleware import CurrentUser, require_roles
from src.core.enums import UserRole
from src.core.response import success_response
from src.db.session import get_db
from src.modules.auth.model import User
from src.modules.property.model import Property
from src.modules.verification.model import VerificationRequest
from src.modules.loan.model import LoanApplication
from src.modules.payment.model import PaymentOrder

router = APIRouter()

admin_only = require_roles(UserRole.ADMIN, UserRole.SUPER_ADMIN)


@router.get("/dashboard")
async def dashboard_stats(user: CurrentUser = Depends(admin_only), db: AsyncSession = Depends(get_db)):
    """Admin dashboard — platform-wide KPIs."""
    users_count = (await db.execute(select(func.count()).select_from(User).where(User.deleted_at.is_(None)))).scalar_one()
    properties_count = (await db.execute(select(func.count()).select_from(Property).where(Property.deleted_at.is_(None)))).scalar_one()
    verifications_count = (await db.execute(select(func.count()).select_from(VerificationRequest).where(VerificationRequest.deleted_at.is_(None)))).scalar_one()
    pending_verifications = (await db.execute(select(func.count()).select_from(VerificationRequest).where(VerificationRequest.status.in_(["SUBMITTED", "AI_PROCESSING", "LAWYER_ASSIGNED"])))).scalar_one()
    loans_count = (await db.execute(select(func.count()).select_from(LoanApplication).where(LoanApplication.deleted_at.is_(None)))).scalar_one()
    revenue = (await db.execute(select(func.coalesce(func.sum(PaymentOrder.amount), 0)).where(PaymentOrder.status == "CAPTURED"))).scalar_one()

    return success_response(data={
        "total_users": users_count, "total_properties": properties_count,
        "total_verifications": verifications_count, "pending_verifications": pending_verifications,
        "total_loans": loans_count, "total_revenue": float(revenue),
    })


@router.get("/users")
async def list_users(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), role: str | None = None, search: str | None = None, user: CurrentUser = Depends(admin_only), db: AsyncSession = Depends(get_db)):
    stmt = select(User).where(User.deleted_at.is_(None))
    if role:
        stmt = stmt.where(User.role == role)
    if search:
        stmt = stmt.where(User.phone.contains(search) | User.full_name.ilike(f"%{search}%"))
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = (await db.execute(count_stmt)).scalar_one()
    stmt = stmt.order_by(User.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    items = list((await db.execute(stmt)).scalars().all())
    from src.modules.auth.schema import UserResponse
    return success_response(
        data=[UserResponse.model_validate(u).model_dump() for u in items],
        meta={"page": page, "page_size": page_size, "total": total, "total_pages": (total + page_size - 1) // page_size},
    )


@router.patch("/users/{user_id}/role")
async def update_user_role(user_id: uuid.UUID, role: str = Query(..., pattern="^(BUYER|LAWYER|BANK_OFFICER|ADMIN)$"), admin: CurrentUser = Depends(require_roles(UserRole.SUPER_ADMIN)), db: AsyncSession = Depends(get_db)):
    from sqlalchemy import update
    stmt = update(User).where(User.id == user_id).values(role=role)
    await db.execute(stmt)
    return success_response(data={"message": f"User role updated to {role}"})


@router.patch("/users/{user_id}/deactivate")
async def deactivate_user(user_id: uuid.UUID, admin: CurrentUser = Depends(admin_only), db: AsyncSession = Depends(get_db)):
    from sqlalchemy import update
    stmt = update(User).where(User.id == user_id).values(is_active=False)
    await db.execute(stmt)
    return success_response(data={"message": "User deactivated"})


@router.get("/verifications")
async def list_all_verifications(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), status: str | None = None, admin: CurrentUser = Depends(admin_only), db: AsyncSession = Depends(get_db)):
    stmt = select(VerificationRequest).where(VerificationRequest.deleted_at.is_(None))
    if status:
        stmt = stmt.where(VerificationRequest.status == status)
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = (await db.execute(count_stmt)).scalar_one()
    stmt = stmt.order_by(VerificationRequest.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    items = list((await db.execute(stmt)).scalars().all())
    from src.modules.verification.schema import VerificationRequestResponse
    return success_response(
        data=[VerificationRequestResponse.model_validate(v).model_dump() for v in items],
        meta={"page": page, "page_size": page_size, "total": total, "total_pages": (total + page_size - 1) // page_size},
    )
