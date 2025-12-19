from __future__ import annotations

import os
from fastapi import Depends, Request, HTTPException

from typing import TYPE_CHECKING

from app.depends.factory import create_employee, get_current_user_profile
from app.infrastructure.unit_of_work import UowDep, UnitOfWork
from app.modules.authorization.application.adapter import CollaboratorAuthorizationAdapter
from app.modules.authorization.application.policies import (
    AuthorizationPolicies,
    CollaboratorPolicy,
    DepartmentPolicy,
    WorkflowPolicy,
)
from app.modules.authorization.application.schemas import UserPermissionContext
from app.modules.authorization.application.service import AuthorizationService
from app.modules.profile.domain.models import Profile
from cores.interface.index import CheckPermissionResult

if TYPE_CHECKING:  # pragma: no cover
    from app.depends.factory import Employee


def build_authorization_service(uow: UnitOfWork) -> AuthorizationService:
    """Helper tạo AuthorizationService với repository tương ứng."""
    return AuthorizationService(uow.authorization_repository)


async def get_authorization_service(uow: UowDep) -> AuthorizationService:
    return build_authorization_service(uow)


async def get_current_permission_context(
    request: Request,
    current_profile: Profile = Depends(get_current_user_profile),
    service: AuthorizationService = Depends(get_authorization_service),
) -> UserPermissionContext:
    """Tải ngữ cảnh phân quyền cho người dùng hiện tại và gắn vào request.state."""

    requester: CheckPermissionResult | None = getattr(request.state, "requester", None)
    user_id = requester.user_id if requester else None

    existing_context = getattr(request.state, "permission_context", None)
    if (
        isinstance(existing_context, UserPermissionContext)
        and existing_context.profile_id == current_profile.id
    ):
        context = existing_context
    else:
        context = await service.get_user_context(
            profile_id=current_profile.id,
            user_id=user_id,
        )

    setattr(request.state, "permission_context", context)
    return context


async def get_authorization_policies(
    request: Request,
    context: UserPermissionContext = Depends(get_current_permission_context),
) -> AuthorizationPolicies:
    """Khởi tạo bộ policy chuẩn dựa trên `UserPermissionContext`."""

    policies = AuthorizationPolicies(context)
    setattr(request.state, "policies", policies)
    return policies


async def get_collaborator_policy(
    policies: AuthorizationPolicies = Depends(get_authorization_policies),
) -> CollaboratorPolicy:
    return policies.collaborator


async def get_workflow_policy(
    policies: AuthorizationPolicies = Depends(get_authorization_policies),
) -> WorkflowPolicy:
    return policies.workflow


async def get_department_policy(
    policies: AuthorizationPolicies = Depends(get_authorization_policies),
) -> DepartmentPolicy:
    return policies.department


def requires_permission(code: str):
    """FastAPI dependency factory to enforce a specific permission code.

    Behavior during refactor transition:
    - If request.state.permission_context exists (set by auth override/tests), use it.
    - If absent and feature flag AUTHZ_POLICY_ENABLED=true → compute context via AuthorizationService and enforce.
    - If absent and feature flag is false → allow (soft-fallback); service/policy layer still validates.
    """

    async def _check_permission(
        request: Request,
        uow: UowDep,
        current_profile: Profile = Depends(get_current_user_profile),
    ) -> None:
        existing_context = getattr(request.state, "permission_context", None)
        if isinstance(existing_context, UserPermissionContext):
            context = existing_context
        else:
            strict = os.getenv("AUTHZ_POLICY_ENABLED", "false").lower() in ("1", "true", "yes")
            if not strict:
                return
            # Strict mode: build context on-the-fly and attach to request
            service = build_authorization_service(uow)
            requester: CheckPermissionResult | None = getattr(request.state, "requester", None)
            user_id = requester.user_id if requester else None
            context = await service.get_user_context(profile_id=current_profile.id, user_id=user_id)
            setattr(request.state, "permission_context", context)

        if not context.has_permission(code):
            raise HTTPException(status_code=403, detail="Forbidden: insufficient permissions")

    return _check_permission


async def get_collaborator_authorization_adapter(
    context: UserPermissionContext = Depends(get_current_permission_context),
    policies: AuthorizationPolicies = Depends(get_authorization_policies),
    profile: Profile = Depends(get_current_user_profile),
    employee: "Employee" = Depends(create_employee),
) -> CollaboratorAuthorizationAdapter:
    """Adapter tiện ích kết hợp policy + dữ liệu legacy Employee."""

    adapter = CollaboratorAuthorizationAdapter(
        context=context,
        policies=policies,
        profile=profile,
        employee=employee,
    )
    return adapter
