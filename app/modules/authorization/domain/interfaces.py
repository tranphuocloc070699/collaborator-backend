from __future__ import annotations

from typing import Protocol

from app.modules.authorization.application.schemas import UserPermissionContext


class AuthorizationRepositoryProtocol(Protocol):
    async def get_roles_with_permissions(self, profile_id: int) -> list["Role"]:
        ...

    async def get_default_role(self, code: str) -> "Role" | None:
        ...


class AuthorizationServiceProtocol(Protocol):
    async def get_user_context(
        self, *, profile_id: int, user_id: int | None = None
    ) -> UserPermissionContext:
        ...
