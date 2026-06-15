"""Config management routes — public configs, feature flags, navigation, admin CRUD."""
import uuid
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from src.core.auth_middleware import CurrentUser, get_current_user, require_roles
from src.core.enums import UserRole
from src.core.exceptions import NotFoundException
from src.core.response import success_response
from src.db.session import get_db
from src.modules.config_mgmt.model import FeatureFlag, NavigationConfig, SystemConfig

router = APIRouter()


# ─── Schemas ───
class ConfigResponse(BaseModel):
    config_key: str; config_value: dict; category: str; description: str | None = None
    model_config = {"from_attributes": True}

class UpsertConfigRequest(BaseModel):
    config_key: str = Field(..., max_length=100)
    config_value: dict
    description: str | None = Field(None, max_length=500)
    category: str = Field(default="GENERAL", max_length=50)
    is_public: bool = False

class FeatureFlagResponse(BaseModel):
    flag_key: str; is_enabled: bool; rollout_percentage: int; description: str | None = None
    model_config = {"from_attributes": True}

class NavConfigResponse(BaseModel):
    platform: str; role: str; menu_items: dict
    model_config = {"from_attributes": True}


# ─── Public endpoints (no auth) ───
@router.get("/public")
async def get_public_configs(db: AsyncSession = Depends(get_db)):
    """Get all public system configs — consumed by frontend/mobile on boot."""
    stmt = select(SystemConfig).where(SystemConfig.is_public.is_(True))
    items = list((await db.execute(stmt)).scalars().all())
    result = {c.config_key: c.config_value for c in items}
    return success_response(data=result)


@router.get("/navigation/{platform}/{role}")
async def get_navigation(platform: str, role: str, db: AsyncSession = Depends(get_db)):
    """Get navigation menu for platform + role — drives all UI menus."""
    stmt = select(NavigationConfig).where(NavigationConfig.platform == platform.upper(), NavigationConfig.role == role.upper(), NavigationConfig.is_active.is_(True))
    nav = (await db.execute(stmt)).scalar_one_or_none()
    if nav is None:
        return success_response(data={"menu_items": []})
    return success_response(data=NavConfigResponse.model_validate(nav).model_dump())


@router.get("/flags")
async def get_feature_flags(user: CurrentUser = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Get feature flags relevant to current user's role."""
    stmt = select(FeatureFlag)
    items = list((await db.execute(stmt)).scalars().all())
    result = {}
    for f in items:
        if f.allowed_roles and user.role.value not in f.allowed_roles:
            continue
        result[f.flag_key] = f.is_enabled
    return success_response(data=result)


# ─── Admin CRUD ───
@router.get("/all")
async def list_all_configs(category: str | None = None, admin: CurrentUser = Depends(require_roles(UserRole.ADMIN, UserRole.SUPER_ADMIN)), db: AsyncSession = Depends(get_db)):
    stmt = select(SystemConfig)
    if category:
        stmt = stmt.where(SystemConfig.category == category)
    items = list((await db.execute(stmt)).scalars().all())
    return success_response(data=[ConfigResponse.model_validate(c).model_dump() for c in items])


@router.put("")
async def upsert_config(body: UpsertConfigRequest, admin: CurrentUser = Depends(require_roles(UserRole.ADMIN, UserRole.SUPER_ADMIN)), db: AsyncSession = Depends(get_db)):
    """Create or update a system config."""
    stmt = select(SystemConfig).where(SystemConfig.config_key == body.config_key)
    existing = (await db.execute(stmt)).scalar_one_or_none()
    if existing:
        await db.execute(update(SystemConfig).where(SystemConfig.config_key == body.config_key).values(config_value=body.config_value, description=body.description, category=body.category, is_public=body.is_public))
    else:
        db.add(SystemConfig(**body.model_dump()))
    await db.flush()
    return success_response(data={"message": f"Config '{body.config_key}' saved"})


@router.delete("/{config_key}")
async def delete_config(config_key: str, admin: CurrentUser = Depends(require_roles(UserRole.SUPER_ADMIN)), db: AsyncSession = Depends(get_db)):
    from sqlalchemy import delete
    stmt = delete(SystemConfig).where(SystemConfig.config_key == config_key)
    result = await db.execute(stmt)
    if result.rowcount == 0:
        raise NotFoundException(f"Config '{config_key}' not found")
    return success_response(data={"message": f"Config '{config_key}' deleted"})
