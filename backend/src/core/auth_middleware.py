"""Auth middleware — JWT authentication dependency.

Extracts user from Authorization header. Used as FastAPI dependency.
"""
import uuid

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.core.enums import UserRole
from src.core.exceptions import ForbiddenException, UnauthorizedException
from src.db.session import get_db
from src.modules.auth.jwt_utils import decode_token

security = HTTPBearer(auto_error=False)


class CurrentUser:
    """Authenticated user context extracted from JWT."""

    def __init__(self, user_id: uuid.UUID, role: UserRole) -> None:
        self.user_id = user_id
        self.role = role


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
) -> CurrentUser:
    """Extract and validate the current user from JWT bearer token.

    Usage in routes:
        @router.get("/me")
        async def me(user: CurrentUser = Depends(get_current_user)):
            ...
    """
    if credentials is None:
        raise UnauthorizedException(
            "Authentication required. Provide a Bearer token."
        )

    payload = decode_token(credentials.credentials)

    if payload.get("type") != "access":
        raise UnauthorizedException("Invalid token type. Use an access token.")

    try:
        user_id = uuid.UUID(payload["sub"])
        role = UserRole(payload["role"])
    except (KeyError, ValueError) as e:
        raise UnauthorizedException("Malformed token payload") from e

    return CurrentUser(user_id=user_id, role=role)


def require_roles(*allowed_roles: UserRole):
    """Role-based access control dependency.

    Usage:
        @router.get("/admin/users")
        async def list_users(
            user: CurrentUser = Depends(require_roles(UserRole.ADMIN, UserRole.SUPER_ADMIN))
        ):
            ...
    """

    async def _check_role(
        user: CurrentUser = Depends(get_current_user),
    ) -> CurrentUser:
        if user.role not in allowed_roles:
            raise ForbiddenException(
                f"This action requires one of: {', '.join(r.value for r in allowed_roles)}"
            )
        return user

    return _check_role
