"""Verification service — business logic."""
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.exceptions import ForbiddenException, NotFoundException, ValidationException
from src.core.logger import logger
from src.modules.property.repository import PropertyRepository
from src.modules.verification.model import VerificationFinding, VerificationReport, VerificationRequest
from src.modules.verification.repository import FindingRepository, VerificationReportRepository, VerificationRequestRepository
from src.modules.verification.schema import (
    CancelVerificationRequest, CreateVerificationRequest, FindingResponse,
    SubmitReportRequest, VerificationReportResponse, VerificationRequestResponse,
)

PRICING = {"BASIC_TITLE": Decimal("999.00"), "COMPREHENSIVE": Decimal("2999.00"), "PREMIUM": Decimal("4999.00")}
SLA_DAYS = {"BASIC_TITLE": 3, "COMPREHENSIVE": 5, "PREMIUM": 7}


class VerificationService:
    def __init__(self, db: AsyncSession) -> None:
        self.req_repo = VerificationRequestRepository(db)
        self.report_repo = VerificationReportRepository(db)
        self.finding_repo = FindingRepository(db)
        self.prop_repo = PropertyRepository(db)
        self.db = db

    async def list_by_user(self, user_id: uuid.UUID, *, page: int = 1, page_size: int = 20, status: str | None = None) -> dict:
        items, total = await self.req_repo.find_by_user(user_id, page=page, page_size=page_size, status=status)
        total_pages = (total + page_size - 1) // page_size
        return {
            "items": [VerificationRequestResponse.model_validate(i).model_dump() for i in items],
            "meta": {"page": page, "page_size": page_size, "total": total, "total_pages": total_pages},
        }

    async def list_by_lawyer(self, lawyer_id: uuid.UUID, *, page: int = 1, page_size: int = 20, status: str | None = None) -> dict:
        items, total = await self.req_repo.find_by_lawyer(lawyer_id, page=page, page_size=page_size, status=status)
        total_pages = (total + page_size - 1) // page_size
        return {
            "items": [VerificationRequestResponse.model_validate(i).model_dump() for i in items],
            "meta": {"page": page, "page_size": page_size, "total": total, "total_pages": total_pages},
        }

    async def get_by_id(self, req_id: uuid.UUID, user_id: uuid.UUID) -> VerificationRequestResponse:
        req = await self.req_repo.find_by_id_and_user(req_id, user_id)
        if req is None:
            raise NotFoundException(f"Verification request '{req_id}' not found")
        return VerificationRequestResponse.model_validate(req)

    async def create(self, user_id: uuid.UUID, data: CreateVerificationRequest) -> VerificationRequestResponse:
        prop = await self.prop_repo.find_by_id(data.property_id)
        if prop is None or prop.user_id != user_id:
            raise NotFoundException(f"Property '{data.property_id}' not found")

        amount = PRICING.get(data.verification_type, Decimal("999.00"))
        due = datetime.now(timezone.utc) + timedelta(days=SLA_DAYS.get(data.verification_type, 5))

        req = VerificationRequest(
            property_id=data.property_id, user_id=user_id,
            verification_type=data.verification_type, priority=data.priority,
            status="PAYMENT_PENDING", total_amount=amount, due_date=due,
        )
        req = await self.req_repo.create(req)
        logger.info("Verification created", req_id=str(req.id), v_type=data.verification_type)
        return VerificationRequestResponse.model_validate(req)

    async def cancel(self, req_id: uuid.UUID, user_id: uuid.UUID, data: CancelVerificationRequest) -> VerificationRequestResponse:
        req = await self.req_repo.find_by_id_and_user(req_id, user_id)
        if req is None:
            raise NotFoundException(f"Verification request '{req_id}' not found")
        if req.status in ("COMPLETED", "CANCELLED"):
            raise ValidationException(f"Cannot cancel verification in '{req.status}' status")

        updated = await self.req_repo.update_by_id(req_id, {"status": "CANCELLED", "cancellation_reason": data.reason})
        return VerificationRequestResponse.model_validate(updated)

    async def assign_lawyer(self, req_id: uuid.UUID, lawyer_id: uuid.UUID) -> VerificationRequestResponse:
        req = await self.req_repo.find_by_id(req_id)
        if req is None:
            raise NotFoundException(f"Verification request '{req_id}' not found")
        if req.status not in ("SUBMITTED", "AI_PROCESSING"):
            raise ValidationException(f"Cannot assign lawyer in '{req.status}' status")

        updated = await self.req_repo.update_by_id(req_id, {
            "assigned_lawyer_id": lawyer_id, "status": "LAWYER_ASSIGNED",
            "lawyer_assigned_at": datetime.now(timezone.utc),
        })
        return VerificationRequestResponse.model_validate(updated)

    async def get_report(self, req_id: uuid.UUID) -> VerificationReportResponse | None:
        report = await self.report_repo.find_by_request(req_id)
        if report is None:
            return None
        return VerificationReportResponse.model_validate(report)

    async def get_findings(self, req_id: uuid.UUID) -> list[FindingResponse]:
        report = await self.report_repo.find_by_request(req_id)
        if report is None:
            return []
        findings = await self.finding_repo.find_by_report(report.id)
        return [FindingResponse.model_validate(f) for f in findings]

    async def submit_report(self, req_id: uuid.UUID, lawyer_id: uuid.UUID, data: SubmitReportRequest) -> VerificationReportResponse:
        req = await self.req_repo.find_by_id(req_id)
        if req is None:
            raise NotFoundException(f"Verification request '{req_id}' not found")
        if req.assigned_lawyer_id != lawyer_id:
            raise ForbiddenException("You are not assigned to this verification")
        if req.status not in ("LAWYER_ASSIGNED", "LAWYER_REVIEW"):
            raise ValidationException(f"Cannot submit report in '{req.status}' status")

        report = VerificationReport(
            request_id=req_id, overall_status=data.overall_status,
            risk_score=data.risk_score, summary=data.summary,
            title_chain_valid=data.title_chain_valid, encumbrance_clear=data.encumbrance_clear,
            litigation_clear=data.litigation_clear, revenue_records_valid=data.revenue_records_valid,
            rera_verified=data.rera_verified, municipal_records_valid=data.municipal_records_valid,
            lawyer_remarks=data.lawyer_remarks, lawyer_signed_at=datetime.now(timezone.utc),
        )
        report = await self.report_repo.create(report)

        if data.findings:
            finding_models = [
                VerificationFinding(
                    report_id=report.id, category=f.category, severity=f.severity,
                    title=f.title, description=f.description, evidence=f.evidence,
                    source=f.source, sequence_order=idx,
                ) for idx, f in enumerate(data.findings)
            ]
            await self.finding_repo.create_many(finding_models)

        await self.req_repo.update_by_id(req_id, {"status": "COMPLETED", "lawyer_completed_at": datetime.now(timezone.utc)})
        logger.info("Report submitted", req_id=str(req_id), status=data.overall_status)
        return VerificationReportResponse.model_validate(report)
