"""Verification repository."""
import uuid
from sqlalchemy import select, update, func
from sqlalchemy.ext.asyncio import AsyncSession
from src.core.base_repository import BaseRepository
from src.modules.verification.model import VerificationRequest, VerificationReport, VerificationFinding


class VerificationRequestRepository(BaseRepository[VerificationRequest]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(VerificationRequest, db)

    async def find_by_user(self, user_id: uuid.UUID, *, page: int = 1, page_size: int = 20, status: str | None = None) -> tuple[list[VerificationRequest], int]:
        filters = [VerificationRequest.user_id == user_id]
        if status:
            filters.append(VerificationRequest.status == status)
        return await self.find_all(page=page, page_size=page_size, filters=filters)

    async def find_by_lawyer(self, lawyer_id: uuid.UUID, *, page: int = 1, page_size: int = 20, status: str | None = None) -> tuple[list[VerificationRequest], int]:
        filters = [VerificationRequest.assigned_lawyer_id == lawyer_id]
        if status:
            filters.append(VerificationRequest.status == status)
        return await self.find_all(page=page, page_size=page_size, filters=filters)

    async def find_by_id_and_user(self, req_id: uuid.UUID, user_id: uuid.UUID) -> VerificationRequest | None:
        stmt = select(VerificationRequest).where(VerificationRequest.id == req_id, VerificationRequest.user_id == user_id, VerificationRequest.deleted_at.is_(None))
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()


class VerificationReportRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def find_by_request(self, request_id: uuid.UUID) -> VerificationReport | None:
        stmt = select(VerificationReport).where(VerificationReport.request_id == request_id).order_by(VerificationReport.version.desc()).limit(1)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, report: VerificationReport) -> VerificationReport:
        self.db.add(report)
        await self.db.flush()
        await self.db.refresh(report)
        return report


class FindingRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def find_by_report(self, report_id: uuid.UUID) -> list[VerificationFinding]:
        stmt = select(VerificationFinding).where(VerificationFinding.report_id == report_id).order_by(VerificationFinding.sequence_order)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def create_many(self, findings: list[VerificationFinding]) -> list[VerificationFinding]:
        self.db.add_all(findings)
        await self.db.flush()
        return findings
