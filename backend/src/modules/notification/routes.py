"""Notification routes."""
import uuid
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from src.core.auth_middleware import CurrentUser, get_current_user
from src.core.response import success_response
from src.db.session import get_db
from src.modules.notification.service import NotificationService

router = APIRouter()


@router.get("")
async def list_notifications(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), unread_only: bool = False, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = NotificationService(db)
    result = await svc.list_notifications(user.user_id, page=page, page_size=page_size, unread_only=unread_only)
    return success_response(data=result["items"], meta=result["meta"])


@router.get("/unread-count")
async def unread_count(user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = NotificationService(db)
    count = await svc.get_unread_count(user.user_id)
    return success_response(data={"count": count})


@router.patch("/{notif_id}/read")
async def mark_read(notif_id: uuid.UUID, user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = NotificationService(db)
    await svc.mark_read(notif_id, user.user_id)
    return success_response(data={"message": "Marked as read"})


@router.post("/read-all")
async def mark_all_read(user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = NotificationService(db)
    count = await svc.mark_all_read(user.user_id)
    return success_response(data={"marked_count": count})
