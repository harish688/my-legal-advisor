"""Support module — tickets, chat messages."""
import uuid
from datetime import datetime
from pydantic import BaseModel, Field
from sqlalchemy import Boolean, DateTime, Integer, String, Text, func, select, update
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, Depends, Query
from src.core.base_entity import Base, BaseEntity
from src.core.auth_middleware import CurrentUser, get_current_user, require_roles
from src.core.enums import UserRole
from src.core.exceptions import NotFoundException
from src.core.response import success_response
from src.db.session import get_db


class SupportTicket(Base, BaseEntity):
    __tablename__ = "support_tickets"
    user_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False, index=True)
    subject: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    priority: Mapped[str] = mapped_column(String(20), nullable=False, default="MEDIUM")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="OPEN", index=True)
    assigned_to: Mapped[uuid.UUID | None] = mapped_column(PG_UUID(as_uuid=True))
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class TicketMessage(Base):
    __tablename__ = "ticket_messages"
    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticket_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False, index=True)
    sender_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    is_internal: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


# ─── Schemas ───
class TicketResponse(BaseModel):
    id: uuid.UUID; user_id: uuid.UUID; subject: str; category: str
    priority: str; status: str; created_at: datetime
    model_config = {"from_attributes": True}

class CreateTicketRequest(BaseModel):
    subject: str = Field(..., max_length=255)
    description: str = Field(..., min_length=10)
    category: str = Field(..., pattern="^(VERIFICATION|LOAN|PAYMENT|ACCOUNT|TECHNICAL|OTHER)$")
    priority: str = Field(default="MEDIUM", pattern="^(LOW|MEDIUM|HIGH|URGENT)$")

class MessageResponse(BaseModel):
    id: uuid.UUID; ticket_id: uuid.UUID; sender_id: uuid.UUID; message: str; created_at: datetime
    model_config = {"from_attributes": True}

class SendMessageRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=5000)


# ─── Routes ───
router = APIRouter()

@router.get("")
async def list_tickets(status: str | None = None, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    stmt = select(SupportTicket).where(SupportTicket.user_id == user.user_id, SupportTicket.deleted_at.is_(None))
    if status:
        stmt = stmt.where(SupportTicket.status == status)
    from sqlalchemy import func as sqlfunc
    total = (await db.execute(select(sqlfunc.count()).select_from(stmt.subquery()))).scalar_one()
    stmt = stmt.order_by(SupportTicket.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    items = list((await db.execute(stmt)).scalars().all())
    return success_response(data=[TicketResponse.model_validate(t).model_dump() for t in items], meta={"page": page, "total": total})

@router.post("", status_code=201)
async def create_ticket(body: CreateTicketRequest, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    ticket = SupportTicket(user_id=user.user_id, **body.model_dump())
    db.add(ticket); await db.flush(); await db.refresh(ticket)
    return success_response(data=TicketResponse.model_validate(ticket).model_dump(), status_code=201)

@router.get("/{ticket_id}")
async def get_ticket(ticket_id: uuid.UUID, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    stmt = select(SupportTicket).where(SupportTicket.id == ticket_id, SupportTicket.user_id == user.user_id)
    ticket = (await db.execute(stmt)).scalar_one_or_none()
    if not ticket:
        raise NotFoundException("Ticket not found")
    return success_response(data=TicketResponse.model_validate(ticket).model_dump())

@router.get("/{ticket_id}/messages")
async def get_messages(ticket_id: uuid.UUID, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    stmt = select(TicketMessage).where(TicketMessage.ticket_id == ticket_id, TicketMessage.is_internal.is_(False)).order_by(TicketMessage.created_at)
    items = list((await db.execute(stmt)).scalars().all())
    return success_response(data=[MessageResponse.model_validate(m).model_dump() for m in items])

@router.post("/{ticket_id}/messages", status_code=201)
async def send_message(ticket_id: uuid.UUID, body: SendMessageRequest, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    msg = TicketMessage(ticket_id=ticket_id, sender_id=user.user_id, message=body.message)
    db.add(msg); await db.flush(); await db.refresh(msg)
    return success_response(data=MessageResponse.model_validate(msg).model_dump(), status_code=201)
