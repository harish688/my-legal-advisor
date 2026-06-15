"""CMS module — articles, FAQs, announcements."""
import uuid
from datetime import datetime
from pydantic import BaseModel, Field
from sqlalchemy import Boolean, DateTime, Integer, String, Text, func, select
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, Depends, Query
from src.core.base_entity import Base
from src.core.auth_middleware import CurrentUser, get_current_user, require_roles
from src.core.enums import UserRole
from src.core.response import success_response
from src.db.session import get_db


class Article(Base):
    __tablename__ = "articles"
    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(300), unique=True, nullable=False, index=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    excerpt: Mapped[str | None] = mapped_column(String(500))
    cover_image_url: Mapped[str | None] = mapped_column(String(512))
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    tags: Mapped[dict | None] = mapped_column(JSONB)
    author_id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    is_published: Mapped[bool] = mapped_column(Boolean, default=False)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    view_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class Faq(Base):
    __tablename__ = "faqs"
    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    question: Mapped[str] = mapped_column(String(500), nullable=False)
    answer: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


# ─── Schemas ───
class ArticleResponse(BaseModel):
    id: uuid.UUID; title: str; slug: str; excerpt: str | None = None
    cover_image_url: str | None = None; category: str; is_published: bool
    view_count: int; created_at: datetime
    model_config = {"from_attributes": True}

class ArticleDetailResponse(ArticleResponse):
    content: str; tags: dict | None = None; author_id: uuid.UUID

class FaqResponse(BaseModel):
    id: uuid.UUID; question: str; answer: str; category: str; sort_order: int
    model_config = {"from_attributes": True}


# ─── Routes ───
router = APIRouter()

@router.get("/articles")
async def list_articles(category: str | None = None, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    stmt = select(Article).where(Article.is_published.is_(True))
    if category:
        stmt = stmt.where(Article.category == category)
    from sqlalchemy import func as sqlfunc
    count = (await db.execute(select(sqlfunc.count()).select_from(stmt.subquery()))).scalar_one()
    stmt = stmt.order_by(Article.published_at.desc()).offset((page - 1) * page_size).limit(page_size)
    items = list((await db.execute(stmt)).scalars().all())
    return success_response(data=[ArticleResponse.model_validate(a).model_dump() for a in items], meta={"page": page, "total": count, "total_pages": (count + page_size - 1) // page_size})

@router.get("/articles/{slug}")
async def get_article(slug: str, db: AsyncSession = Depends(get_db)):
    from src.core.exceptions import NotFoundException
    from sqlalchemy import update
    stmt = select(Article).where(Article.slug == slug, Article.is_published.is_(True))
    article = (await db.execute(stmt)).scalar_one_or_none()
    if not article:
        raise NotFoundException(f"Article '{slug}' not found")
    await db.execute(update(Article).where(Article.id == article.id).values(view_count=Article.view_count + 1))
    return success_response(data=ArticleDetailResponse.model_validate(article).model_dump())

@router.get("/faqs")
async def list_faqs(category: str | None = None, db: AsyncSession = Depends(get_db)):
    stmt = select(Faq).where(Faq.is_active.is_(True))
    if category:
        stmt = stmt.where(Faq.category == category)
    stmt = stmt.order_by(Faq.sort_order)
    items = list((await db.execute(stmt)).scalars().all())
    return success_response(data=[FaqResponse.model_validate(f).model_dump() for f in items])
