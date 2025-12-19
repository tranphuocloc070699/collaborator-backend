from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Optional, TYPE_CHECKING

from app.modules.authorization.application.policies import AuthorizationPolicies
from app.modules.authorization.application.schemas import UserPermissionContext

if TYPE_CHECKING:  # pragma: no cover
    from app.depends.factory import Employee
    from app.modules.authorization.application.schemas import RoleContext
    from app.modules.profile.domain.models import Profile


@dataclass(frozen=True)
class WorkflowSnapshot:
    step_id: int | None
    next_step_id: int | None
    to_target: str | None
    after_state: str | None
    editor: str | None


class CollaboratorAuthorizationAdapter:
    """
    Adapter gom toàn bộ thông tin phân quyền/role cho user hiện tại
    (dựa trên UserPermissionContext và AuthorizationPolicies).

    Giai đoạn chuyển tiếp: vẫn giữ tham chiếu legacy `Employee` để các service
    cũ có thể hoạt động cho tới khi hoàn tất refactor.
    """

    def __init__(
        self,
        *,
        context: UserPermissionContext,
        policies: AuthorizationPolicies,
        profile: "Profile",
        employee: "Employee",
    ) -> None:
        self._context = context
        self._policies = policies
        self._profile = profile
        self._employee = employee

        self._workflow_snapshot = self._build_workflow_snapshot(employee)
        self._department_ids = list(getattr(employee, "dep_ids_of_current_user", []) or [])
        self._head_department_id = getattr(employee, "head_dep_id", None)
        self._primary_role_code = self._resolve_primary_role_code(context.roles)

    @property
    def context(self) -> UserPermissionContext:
        return self._context

    @property
    def policies(self) -> AuthorizationPolicies:
        return self._policies

    @property
    def profile(self) -> "Profile":  # pragma: no cover - used at runtime
        return self._profile

    @property
    def employee(self) -> "Employee":  # pragma: no cover - legacy access
        return self._employee

    @property
    def workflow(self) -> WorkflowSnapshot:
        return self._workflow_snapshot

    @property
    def department_ids(self) -> List[int]:
        return self._department_ids

    @property
    def head_department_id(self) -> int | None:
        return self._head_department_id

    @property
    def primary_role_code(self) -> str | None:
        return self._primary_role_code

    @property
    def role_codes(self) -> List[str]:
        return [role.code for role in self._context.roles]

    @staticmethod
    def _build_workflow_snapshot(employee: "Employee") -> WorkflowSnapshot:
        workflow = getattr(employee, "workflow", None)
        if workflow is None:
            return WorkflowSnapshot(None, None, None, None, None)
        return WorkflowSnapshot(
            step_id=getattr(workflow, "step_id", None),
            next_step_id=getattr(workflow, "next_step_id", None),
            to_target=getattr(workflow, "to_target", None),
            after_state=getattr(workflow, "after_state", None),
            editor=getattr(workflow, "editor", None),
        )

    @staticmethod
    def _resolve_primary_role_code(roles: Iterable["RoleContext"]) -> str | None:
        role_list = list(roles)
        if not role_list:
            return None
        sorted_roles = sorted(
            role_list,
            key=lambda role: (role.level if role.level is not None else -1, role.code),
            reverse=True,
        )
        return sorted_roles[0].code if sorted_roles else None


__all__ = [
    "CollaboratorAuthorizationAdapter",
    "WorkflowSnapshot",
]
