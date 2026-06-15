"""Verification routes."""
import uuid
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from src.core.auth_middleware import CurrentUser, get_current_user, require_roles
from src.core.enums import UserRole
from src.core.response import success_response
from src.db.session import get_db
from src.modules.verification.schema import CancelVerificationRequest, CreateVerificationRequest, LawyerAssignRequest, SubmitReportRequest
from src.modules.verification.service import VerificationService

router = APIRouter()


@router.get("")
async def list_verifications(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), status: str | None = None, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """List verification requests for current user."""
    svc = VerificationService(db)
    result = await svc.list_by_user(user.user_id, page=page, page_size=page_size, status=status)
    return success_response(data=result["items"], meta=result["meta"])


@router.get("/assigned")
async def list_assigned(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), status: str | None = None, user: CurrentUser = Depends(require_roles(UserRole.LAWYER)), db: AsyncSession = Depends(get_db)):
    """List verifications assigned to current lawyer."""
    svc = VerificationService(db)
    result = await svc.list_by_lawyer(user.user_id, page=page, page_size=page_size, status=status)
    return success_response(data=result["items"], meta=result["meta"])


@router.get("/{req_id}")
async def get_verification(req_id: uuid.UUID, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = VerificationService(db)
    result = await svc.get_by_id(req_id, user.user_id)
    return success_response(data=result.model_dump())


@router.post("", status_code=201)
async def create_verification(body: CreateVerificationRequest, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = VerificationService(db)
    result = await svc.create(user.user_id, body)
    return success_response(data=result.model_dump(), status_code=201)


@router.post("/{req_id}/cancel")
async def cancel_verification(req_id: uuid.UUID, body: CancelVerificationRequest, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = VerificationService(db)
    result = await svc.cancel(req_id, user.user_id, body)
    return success_response(data=result.model_dump())


@router.post("/{req_id}/assign-lawyer")
async def assign_lawyer(req_id: uuid.UUID, body: LawyerAssignRequest, user: CurrentUser = Depends(require_roles(UserRole.ADMIN, UserRole.SUPER_ADMIN)), db: AsyncSession = Depends(get_db)):
    svc = VerificationService(db)
    result = await svc.assign_lawyer(req_id, body.lawyer_id)
    return success_response(data=result.model_dump())


@router.get("/{req_id}/report")
async def get_report(req_id: uuid.UUID, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = VerificationService(db)
    report = await svc.get_report(req_id)
    return success_response(data=report.model_dump() if report else None)


@router.get("/{req_id}/findings")
async def get_findings(req_id: uuid.UUID, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = VerificationService(db)
    findings = await svc.get_findings(req_id)
    return success_response(data=[f.model_dump() for f in findings])


@router.post("/{req_id}/report")
async def submit_report(req_id: uuid.UUID, body: SubmitReportRequest, user: CurrentUser = Depends(require_roles(UserRole.LAWYER)), db: AsyncSession = Depends(get_db)):
    svc = VerificationService(db)
    result = await svc.submit_report(req_id, user.user_id, body)
    return success_response(data=result.model_dump())
