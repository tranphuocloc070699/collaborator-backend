from __future__ import annotations

from typing import Iterable, Optional, TYPE_CHECKING

from app.modules.authorization.application.schemas import UserPermissionContext
from app.shared.enums.collaborator_enum import WorkflowEnum

if TYPE_CHECKING:  # pragma: no cover
    from app.modules.collaborator.domain.models import Collaborator


class BasePolicy:
    """Lớp cơ sở cho mọi policy, bọc quanh `UserPermissionContext`."""

    def __init__(self, context: UserPermissionContext) -> None:
        self._context = context

    @property
    def context(self) -> UserPermissionContext:
        return self._context

    def has_permission(self, code: str) -> bool:
        return self._context.has_permission(code)


class CollaboratorPolicy(BasePolicy):
    """Chứa các rule phân quyền liên quan tới collaborator."""

    def can_create(self) -> bool:
        return self.has_permission("collaborator.create")

    def can_view(
        self,
        collaborator: "Collaborator",
        *,
        follower_profile_ids: Optional[Iterable[int]] = None,
    ) -> bool:
        if self.has_permission("collaborator.view.all"):
            return True

        visibility = set(self.context.scopes.get("collaborator_visibility", []))

        if "self" in visibility and collaborator.proposer_id == self.context.profile_id:
            return True

        follower_ids = set()
        if follower_profile_ids is not None:
            follower_ids.update(follower_profile_ids)
        else:
            followers = getattr(collaborator, "followers", None)
            if followers:
                for follower in followers:
                    follower_id = getattr(follower, "id", None)
                    if follower_id is None:
                        follower_id = getattr(follower, "profile_id", None)
                    if follower_id is not None:
                        follower_ids.add(follower_id)
                follower_ids.discard(None)

        if "follow" in visibility and self.context.profile_id in follower_ids:
            return True

        if "department" in visibility:
            department_ids = set(self.context.scopes.get("department_ids", []))
            if collaborator.department_id in department_ids:
                return True

        return False

    def can_update_draft(
        self, collaborator: "Collaborator", *, expected_editor: str | None = None
    ) -> bool:
        if self.has_permission("collaborator.update.all"):
            return True

        if collaborator.state == WorkflowEnum.STATE_BBT_APPROVED:
            return False

        editor = getattr(collaborator, "editor", None)
        if (
            expected_editor is not None
            and editor == expected_editor
            and collaborator.state != WorkflowEnum.STATE_BBT_APPROVED
        ):
            return True

        if self.has_permission("collaborator.update.draft_self"):
            if collaborator.proposer_id == self.context.profile_id:
                return True

        if self.has_permission("collaborator.update.draft_department"):
            department_ids = set(self.context.scopes.get("department_ids", []))
            if collaborator.department_id in department_ids:
                return True

        return False

    def can_request_reupdate(self) -> bool:
        return self.has_permission("collaborator.reupdate.request")

    def can_request_delete(self) -> bool:
        return self.has_permission("collaborator.delete.request")

    def can_execute_delete(self) -> bool:
        return self.has_permission("collaborator.delete.execute_any")

    def can_deactivate(self) -> bool:
        return self.has_permission("collaborator.state.deactivate")

    def can_activate(self) -> bool:
        return self.has_permission("collaborator.state.activate")


class WorkflowPolicy(BasePolicy):
    """Chứa rule cho luồng phê duyệt (approve/reject/delete)."""

    _APPROVE_MAP = {
        WorkflowEnum.STEP_ID_TRUONG_PHONG: "workflow.approve.step_truong_phong",
        WorkflowEnum.STEP_ID_TRINH_THI_LE: "workflow.approve.step_trinh_thi_le",
        WorkflowEnum.STEP_ID_BBT: "workflow.approve.step_bbt",
    }

    _REJECT_MAP = {
        WorkflowEnum.STEP_ID_TRUONG_PHONG: "workflow.reject.step_truong_phong",
        WorkflowEnum.STEP_ID_TRINH_THI_LE: "workflow.reject.step_trinh_thi_le",
        WorkflowEnum.STEP_ID_BBT: "workflow.reject.step_bbt",
    }

    _APPROVE_DELETE_MAP = {
        WorkflowEnum.STEP_ID_TRUONG_PHONG: "workflow.approve_delete.step_truong_phong",
        WorkflowEnum.STEP_ID_TRINH_THI_LE: "workflow.approve_delete.step_trinh_thi_le",
        WorkflowEnum.STEP_ID_BBT: "workflow.approve_delete.step_bbt",
    }

    def can_approve(self, step_id: int, *, use_secret: bool = False) -> bool:
        if use_secret:
            return self.has_permission("workflow.secret.approve")
        return self.has_permission(self._APPROVE_MAP.get(step_id, ""))

    def can_reject(self, step_id: int, *, use_secret: bool = False) -> bool:
        if use_secret:
            return self.has_permission("workflow.secret.reject")
        return self.has_permission(self._REJECT_MAP.get(step_id, ""))

    def can_approve_delete(self, step_id: int, *, use_secret: bool = False) -> bool:
        if use_secret:
            return self.has_permission("workflow.secret.approve_delete")
        return self.has_permission(self._APPROVE_DELETE_MAP.get(step_id, ""))


class DepartmentPolicy(BasePolicy):
    """Rule hỗ trợ thao tác trên phòng ban và phạm vi dữ liệu."""

    def can_view(self, department_id: Optional[int]) -> bool:
        if self.has_permission("collaborator.view.all"):
            return True
        if department_id is None:
            return False
        department_ids = set(self.context.scopes.get("department_ids", []))
        return department_id in department_ids

    def can_manage(self, department_id: Optional[int]) -> bool:
        if department_id is None:
            return False
        department_ids = set(self.context.scopes.get("department_ids", []))
        return department_id in department_ids


class AuthorizationPolicies:
    """Convenience wrapper khởi tạo các policy dựa trên `UserPermissionContext`."""

    def __init__(self, context: UserPermissionContext) -> None:
        self.context = context
        self.collaborator = CollaboratorPolicy(context)
        self.workflow = WorkflowPolicy(context)
        self.department = DepartmentPolicy(context)


__all__ = [
    "AuthorizationPolicies",
    "BasePolicy",
    "CollaboratorPolicy",
    "DepartmentPolicy",
    "WorkflowPolicy",
]
