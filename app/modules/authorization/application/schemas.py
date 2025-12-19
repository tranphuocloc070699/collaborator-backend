from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class PermissionDTO(BaseModel):
    code: str
    resource: str
    action: str
    scope: Optional[str] = None
    description: Optional[str] = None
    metadata: Dict[str, Any] | None = None


class RoleContext(BaseModel):
    code: str
    name: str
    level: Optional[int] = None
    description: Optional[str] = None
    metadata: Dict[str, Any] | None = None


class UserPermissionContext(BaseModel):
    user_id: Optional[int]
    profile_id: int
    roles: List[RoleContext] = Field(default_factory=list)
    permissions: List[PermissionDTO] = Field(default_factory=list)
    scopes: Dict[str, Any] = Field(default_factory=dict)

    def has_permission(self, code: str) -> bool:
        return any(permission.code == code for permission in self.permissions)

    def list_permission_codes(self) -> List[str]:
        return [permission.code for permission in self.permissions]
