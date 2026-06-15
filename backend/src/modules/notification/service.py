"""Notification schema + repo + service + routes — full module."""
import uuid
from datetime import datetime
from pydantic import BaseModel, Field
from sqlalchemy import select, update, func
from sqlalchemy.ext.asyncio import AsyncSession
from src.modules.notification.model import Notification


# ─── Schemas ───
class NotificationResponse(BaseModel):
    id: uuid.UUID; user_id: uuid.UUID; type: str; channel: str
    title: str; body: str; data: dict | None = None
    is_read: bool; action_url: str | None = None; created_at: datetime
    model_config = {"from_attributes": True}

class SendNotificationRequest(BaseModel):
    user_id: uuid.UUID; type: str; title: str = Field(..., max_length=255)
    body: str; data: dict | None = None; channel: str = "IN_APP"
    action_url: str | None = None


# ─── Repository ───
class NotificationRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def find_by_user(self, user_id: uuid.UUID, *, page: int = 1, page_size: int = 20, unread_only: bool = False) -> tuple[list[Notification], int]:
        stmt = select(Notification).where(Notification.user_id == user_id)
        if unread_only:
            stmt = stmt.where(Notification.is_read.is_(False))
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await self.db.execute(count_stmt)).scalar_one()
        stmt = stmt.order_by(Notification.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
        items = list((await self.db.execute(stmt)).scalars().all())
        return items, total

    async def mark_read(self, notif_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        stmt = update(Notification).where(Notification.id == notif_id, Notification.user_id == user_id).values(is_read=True, read_at=func.now())
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    async def mark_all_read(self, user_id: uuid.UUID) -> int:
        stmt = update(Notification).where(Notification.user_id == user_id, Notification.is_read.is_(False)).values(is_read=True, read_at=func.now())
        result = await self.db.execute(stmt)
        return result.rowcount

    async def create(self, notif: Notification) -> Notification:
        self.db.add(notif)
        await self.db.flush()
        await self.db.refresh(notif)
        return notif

    async def unread_count(self, user_id: uuid.UUID) -> int:
        stmt = select(func.count()).select_from(Notification).where(Notification.user_id == user_id, Notification.is_read.is_(False))
        return (await self.db.execute(stmt)).scalar_one()


# ─── Service ───
class NotificationService:
    def __init__(self, db: AsyncSession) -> None:
        self.repo = NotificationRepository(db)

    async def list_notifications(self, user_id: uuid.UUID, *, page: int = 1, page_size: int = 20, unread_only: bool = False) -> dict:
        items, total = await self.repo.find_by_user(user_id, page=page, page_size=page_size, unread_only=unread_only)
        return {"items": [NotificationResponse.model_validate(n).model_dump() for n in items], "meta": {"page": page, "page_size": page_size, "total": total, "total_pages": (total + page_size - 1) // page_size}}

    async def mark_read(self, notif_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        return await self.repo.mark_read(notif_id, user_id)

    async def mark_all_read(self, user_id: uuid.UUID) -> int:
        return await self.repo.mark_all_read(user_id)

    async def get_unread_count(self, user_id: uuid.UUID) -> int:
        return await self.repo.unread_count(user_id)

    async def send(self, data: SendNotificationRequest) -> NotificationResponse:
        notif = Notification(user_id=data.user_id, type=data.type, channel=data.channel, title=data.title, body=data.body, data=data.data, action_url=data.action_url)
        notif = await self.repo.create(notif)
        # TODO: Push notification via FCM / SMS / Email based on channel
        return NotificationResponse.model_validate(notif)
