from __future__ import annotations

import time
from typing import Any, Dict, Iterable, List, Optional

from app.modules.authorization.application.schemas import (
    PermissionDTO,
    RoleContext,
    UserPermissionContext,
)
from app.modules.authorization.domain.interfaces import (
    AuthorizationRepositoryProtocol,
    AuthorizationServiceProtocol,
)
from app.modules.authorization.domain.models import Permission, Role


class AuthorizationService(AuthorizationServiceProtocol):
    """Service chịu trách nhiệm dựng ngữ cảnh phân quyền cho người dùng."""

    def __init__(
        self,
        repository: AuthorizationRepositoryProtocol,
        *,
        default_role_code: str = "ANYONE",
        cache_ttl_seconds: int | None = 300,
    ) -> None:
        self._repository = repository
        self._default_role_code = default_role_code
        self._cache_ttl = cache_ttl_seconds
        self._cache: dict[int, tuple[float, UserPermissionContext]] = {}

    async def get_user_context(
        self, *, profile_id: int, user_id: int | None = None
    ) -> UserPermissionContext:
        cached = self._get_from_cache(profile_id)
        if cached:
            return cached

        roles = await self._repository.get_roles_with_permissions(profile_id)
        if not roles and self._default_role_code:
            default_role = await self._repository.get_default_role(self._default_role_code)
            if default_role:
                roles = [default_role]

        role_contexts = [self._to_role_context(role) for role in roles]
        permissions = self._build_permission_dtos(roles)

        context = UserPermissionContext(
            user_id=user_id,
            profile_id=profile_id,
            roles=role_contexts,
            permissions=permissions,
            scopes=self._build_scopes(roles),
        )

        self._store_to_cache(profile_id, context)
        return context

    def invalidate_cache(self, profile_id: int) -> None:
        if profile_id in self._cache:
            self._cache.pop(profile_id, None)

    def _build_permission_dtos(self, roles: Iterable[Role]) -> List[PermissionDTO]:
        permission_map: Dict[str, PermissionDTO] = {}
        for role in roles:
            for permission in role.permissions:
                if permission.code not in permission_map:
                    permission_map[permission.code] = self._to_permission_dto(permission)
        return list(permission_map.values())

    def _build_scopes(self, roles: Iterable[Role]) -> Dict[str, Any]:
        scopes: Dict[str, Any] = {}
        for role in roles:
            if not role.extra:
                continue
            role_scope = role.extra.get("scopes")
            if isinstance(role_scope, dict):
                for key, value in role_scope.items():
                    scopes.setdefault(key, set())
                    target = scopes[key]
                    if isinstance(target, set):
                        if isinstance(value, (list, tuple, set)):
                            target.update(value)
                        else:
                            target.add(value)
                    else:
                        scopes[key] = value
        # Chuẩn hoá set -> list để Pydantic serialize tốt
        normalized: Dict[str, Any] = {}
        for key, value in scopes.items():
            if isinstance(value, set):
                normalized[key] = sorted(value)
            else:
                normalized[key] = value
        return normalized

    def _to_role_context(self, role: Role) -> RoleContext:
        return RoleContext(
            code=role.code,
            name=role.name,
            level=role.level,
            description=role.description,
            metadata=role.extra or {},
        )

    def _to_permission_dto(self, permission: Permission) -> PermissionDTO:
        return PermissionDTO(
            code=permission.code,
            resource=permission.resource,
            action=permission.action,
            scope=permission.scope,
            description=permission.description,
            metadata=permission.extra or {},
        )

    def _get_from_cache(self, profile_id: int) -> Optional[UserPermissionContext]:
        if self._cache_ttl is None:
            return None
        cached = self._cache.get(profile_id)
        if not cached:
            return None
        expires_at, context = cached
        if expires_at < time.time():
            self._cache.pop(profile_id, None)
            return None
        return context

    def _store_to_cache(self, profile_id: int, context: UserPermissionContext) -> None:
        if self._cache_ttl is None:
            return
        self._cache[profile_id] = (time.time() + self._cache_ttl, context)

