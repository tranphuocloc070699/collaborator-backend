"""
Unit tests for Authorization Policies.

Tests cover:
- CollaboratorPolicy: view, create, update, delete permissions
- WorkflowPolicy: approve, reject, delete workflow steps
- DepartmentPolicy: department-scoped permissions
- AuthorizationPolicies: wrapper functionality
"""
from __future__ import annotations

from unittest.mock import MagicMock
from typing import TYPE_CHECKING

import pytest

from app.modules.authorization.application.policies import (
    AuthorizationPolicies,
    BasePolicy,
    CollaboratorPolicy,
    DepartmentPolicy,
    WorkflowPolicy,
)
from app.modules.authorization.application.schemas import UserPermissionContext, RoleContext, PermissionDTO
from app.shared.enums.collaborator_enum import WorkflowEnum

if TYPE_CHECKING:  # pragma: no cover
    from app.modules.collaborator.domain.models import Collaborator


class TestBasePolicy:
    """Test suite for BasePolicy."""

    @pytest.fixture
    def mock_context(self) -> UserPermissionContext:
        """Create a mock UserPermissionContext."""
        return UserPermissionContext(
            profile_id=42,
            user_id=1,
            roles=[
                RoleContext(code="ANYONE", name="Người đề xuất", level=10),
            ],
            permissions=[
                PermissionDTO(code="test.permission", resource="test", action="permission"),
            ],
            scopes={"test_scope": ["value1", "value2"]},
        )

    def test_init(self, mock_context: UserPermissionContext):
        """Test BasePolicy initialization."""
        policy = BasePolicy(mock_context)
        assert policy.context == mock_context

    def test_has_permission_true(self, mock_context: UserPermissionContext):
        """Test has_permission returns True for existing permission."""
        policy = BasePolicy(mock_context)
        assert policy.has_permission("test.permission") is True

    def test_has_permission_false(self, mock_context: UserPermissionContext):
        """Test has_permission returns False for non-existing permission."""
        policy = BasePolicy(mock_context)
        assert policy.has_permission("nonexistent.permission") is False


class TestCollaboratorPolicy:
    """Test suite for CollaboratorPolicy."""

    @pytest.fixture
    def anyone_context(self) -> UserPermissionContext:
        """Context for ANYONE role."""
        return UserPermissionContext(
            profile_id=42,
            user_id=1,
            roles=[RoleContext(code="ANYONE", name="Người đề xuất", level=10)],
            permissions=[
                PermissionDTO(code="collaborator.create", resource="collaborator", action="create"),
                PermissionDTO(code="collaborator.view.self_follow", resource="collaborator", action="view", scope="self_follow"),
                PermissionDTO(code="collaborator.update.draft_self", resource="collaborator", action="update", scope="draft_self"),
                PermissionDTO(code="collaborator.reupdate.request", resource="collaborator", action="reupdate", scope="request"),
                PermissionDTO(code="collaborator.delete.request", resource="collaborator", action="delete", scope="request"),
            ],
            scopes={
                "collaborator_visibility": ["self", "follow"],
                "department_ids": [10, 20],
            },
        )

    @pytest.fixture
    def admin_context(self) -> UserPermissionContext:
        """Context for admin-level role (TRINH_THI_LE)."""
        return UserPermissionContext(
            profile_id=99,
            user_id=2,
            roles=[RoleContext(code="TRINH_THI_LE", name="Ban Hành chính", level=50)],
            permissions=[
                PermissionDTO(code="collaborator.view.all", resource="collaborator", action="view", scope="all"),
                PermissionDTO(code="collaborator.update.all", resource="collaborator", action="update", scope="all"),
                PermissionDTO(code="collaborator.delete.execute_any", resource="collaborator", action="delete", scope="execute_any"),
                PermissionDTO(code="collaborator.state.deactivate", resource="collaborator", action="state", scope="deactivate"),
                PermissionDTO(code="collaborator.state.activate", resource="collaborator", action="state", scope="activate"),
            ],
            scopes={
                "collaborator_visibility": ["all"],
                "department_ids": [],
            },
        )

    @pytest.fixture
    def mock_collaborator(self) -> MagicMock:
        """Create a mock collaborator."""
        collaborator = MagicMock()
        collaborator.id = 123
        collaborator.proposer_id = 42
        collaborator.department_id = 10
        collaborator.state = WorkflowEnum.STATE_NEW
        collaborator.editor = "user_42"
        collaborator.followers = []
        return collaborator

    def test_can_create_with_permission(self, anyone_context: UserPermissionContext):
        """Test can_create returns True when user has permission."""
        policy = CollaboratorPolicy(anyone_context)
        assert policy.can_create() is True

    def test_can_create_without_permission(self):
        """Test can_create returns False when user lacks permission."""
        context = UserPermissionContext(
            profile_id=42,
            user_id=1,
            roles=[],
            permissions=[],
            scopes={},
        )
        policy = CollaboratorPolicy(context)
        assert policy.can_create() is False

    def test_can_view_with_all_permission(self, admin_context: UserPermissionContext, mock_collaborator: MagicMock):
        """Test can_view returns True for admin with view.all permission."""
        policy = CollaboratorPolicy(admin_context)
        assert policy.can_view(mock_collaborator) is True

    def test_can_view_as_proposer(self, anyone_context: UserPermissionContext, mock_collaborator: MagicMock):
        """Test can_view returns True when user is the proposer."""
        mock_collaborator.proposer_id = 42  # Same as context profile_id
        policy = CollaboratorPolicy(anyone_context)
        assert policy.can_view(mock_collaborator) is True

    def test_can_view_as_follower(self, anyone_context: UserPermissionContext, mock_collaborator: MagicMock):
        """Test can_view returns True when user is a follower."""
        mock_collaborator.proposer_id = 999  # Different from context profile_id
        
        # Mock follower - policy checks both .id and .profile_id
        mock_follower = MagicMock()
        mock_follower.id = None  # First check for .id
        mock_follower.profile_id = 42  # Then check for .profile_id (same as context profile_id)
        mock_collaborator.followers = [mock_follower]
        
        policy = CollaboratorPolicy(anyone_context)
        assert policy.can_view(mock_collaborator) is True

    def test_can_view_same_department(self, anyone_context: UserPermissionContext, mock_collaborator: MagicMock):
        """Test can_view returns True for same department."""
        mock_collaborator.proposer_id = 999  # Different from context profile_id
        mock_collaborator.department_id = 10  # Same as in context scopes
        mock_collaborator.followers = []
        
        # Add department visibility
        anyone_context.scopes["collaborator_visibility"] = ["department"]
        
        policy = CollaboratorPolicy(anyone_context)
        assert policy.can_view(mock_collaborator) is True

    def test_can_view_denied(self, anyone_context: UserPermissionContext, mock_collaborator: MagicMock):
        """Test can_view returns False when no conditions are met."""
        mock_collaborator.proposer_id = 999  # Different from context profile_id
        mock_collaborator.department_id = 999  # Different from context departments
        mock_collaborator.followers = []
        
        # Remove self visibility
        anyone_context.scopes["collaborator_visibility"] = []
        
        policy = CollaboratorPolicy(anyone_context)
        assert policy.can_view(mock_collaborator) is False

    def test_can_update_draft_with_all_permission(self, admin_context: UserPermissionContext, mock_collaborator: MagicMock):
        """Test can_update_draft returns True for admin with update.all permission."""
        policy = CollaboratorPolicy(admin_context)
        assert policy.can_update_draft(mock_collaborator) is True

    def test_can_update_draft_bbt_approved_denied(self, anyone_context: UserPermissionContext, mock_collaborator: MagicMock):
        """Test can_update_draft returns False for BBT approved collaborator even for proposer."""
        mock_collaborator.state = WorkflowEnum.STATE_BBT_APPROVED
        mock_collaborator.proposer_id = 42  # Same as context profile_id
        policy = CollaboratorPolicy(anyone_context)
        assert policy.can_update_draft(mock_collaborator) is False

    def test_can_update_draft_admin_override_bbt_approved(self, admin_context: UserPermissionContext, mock_collaborator: MagicMock):
        """Test can_update_draft returns True for admin even when BBT approved (update.all permission)."""
        mock_collaborator.state = WorkflowEnum.STATE_BBT_APPROVED
        policy = CollaboratorPolicy(admin_context)
        assert policy.can_update_draft(mock_collaborator) is True

    def test_can_update_draft_as_proposer(self, anyone_context: UserPermissionContext, mock_collaborator: MagicMock):
        """Test can_update_draft returns True when user is proposer."""
        mock_collaborator.proposer_id = 42  # Same as context profile_id
        mock_collaborator.state = WorkflowEnum.STATE_NEW
        policy = CollaboratorPolicy(anyone_context)
        assert policy.can_update_draft(mock_collaborator) is True

    def test_can_update_draft_with_expected_editor(self, anyone_context: UserPermissionContext, mock_collaborator: MagicMock):
        """Test can_update_draft returns True when expected_editor matches."""
        mock_collaborator.editor = "user_42"
        mock_collaborator.state = WorkflowEnum.STATE_NEW
        policy = CollaboratorPolicy(anyone_context)
        assert policy.can_update_draft(mock_collaborator, expected_editor="user_42") is True

    def test_can_update_draft_department_permission(self):
        """Test can_update_draft with department permission."""
        context = UserPermissionContext(
            profile_id=42,
            user_id=1,
            roles=[RoleContext(code="TRUONG_PHONG", name="Trưởng phòng", level=30)],
            permissions=[
                PermissionDTO(code="collaborator.update.draft_department", resource="collaborator", action="update", scope="draft_department"),
            ],
            scopes={"department_ids": [10, 20]},
        )
        
        collaborator = MagicMock()
        collaborator.proposer_id = 999  # Different from context profile_id
        collaborator.department_id = 10  # Same as in context scopes
        collaborator.state = WorkflowEnum.STATE_NEW
        
        policy = CollaboratorPolicy(context)
        assert policy.can_update_draft(collaborator) is True

    def test_can_request_reupdate(self, anyone_context: UserPermissionContext):
        """Test can_request_reupdate returns True when user has permission."""
        policy = CollaboratorPolicy(anyone_context)
        assert policy.can_request_reupdate() is True

    def test_can_request_delete(self, anyone_context: UserPermissionContext):
        """Test can_request_delete returns True when user has permission."""
        policy = CollaboratorPolicy(anyone_context)
        assert policy.can_request_delete() is True

    def test_can_execute_delete(self, admin_context: UserPermissionContext):
        """Test can_execute_delete returns True when user has permission."""
        policy = CollaboratorPolicy(admin_context)
        assert policy.can_execute_delete() is True

    def test_can_deactivate(self, admin_context: UserPermissionContext):
        """Test can_deactivate returns True when user has permission."""
        policy = CollaboratorPolicy(admin_context)
        assert policy.can_deactivate() is True

    def test_can_activate(self, admin_context: UserPermissionContext):
        """Test can_activate returns True when user has permission."""
        policy = CollaboratorPolicy(admin_context)
        assert policy.can_activate() is True


class TestWorkflowPolicy:
    """Test suite for WorkflowPolicy."""

    @pytest.fixture
    def truong_phong_context(self) -> UserPermissionContext:
        """Context for TRUONG_PHONG role."""
        return UserPermissionContext(
            profile_id=42,
            user_id=1,
            roles=[RoleContext(code="TRUONG_PHONG", name="Trưởng phòng", level=30)],
            permissions=[
                PermissionDTO(code="workflow.approve.step_truong_phong", resource="workflow", action="approve", scope="step_truong_phong"),
                PermissionDTO(code="workflow.reject.step_truong_phong", resource="workflow", action="reject", scope="step_truong_phong"),
                PermissionDTO(code="workflow.approve_delete.step_truong_phong", resource="workflow", action="approve_delete", scope="step_truong_phong"),
            ],
            scopes={},
        )

    @pytest.fixture
    def special_context(self) -> UserPermissionContext:
        """Context for SPECIAL role (email secret)."""
        return UserPermissionContext(
            profile_id=-1,
            user_id=-1,
            roles=[RoleContext(code="SPECIAL", name="Email Secret Approver", level=60)],
            permissions=[
                PermissionDTO(code="workflow.secret.approve", resource="workflow", action="secret", scope="approve"),
                PermissionDTO(code="workflow.secret.reject", resource="workflow", action="secret", scope="reject"),
                PermissionDTO(code="workflow.secret.approve_delete", resource="workflow", action="secret", scope="approve_delete"),
            ],
            scopes={},
        )

    def test_can_approve_truong_phong_step(self, truong_phong_context: UserPermissionContext):
        """Test can_approve returns True for TRUONG_PHONG step."""
        policy = WorkflowPolicy(truong_phong_context)
        assert policy.can_approve(WorkflowEnum.STEP_ID_TRUONG_PHONG) is True

    def test_can_approve_wrong_step(self, truong_phong_context: UserPermissionContext):
        """Test can_approve returns False for wrong step."""
        policy = WorkflowPolicy(truong_phong_context)
        assert policy.can_approve(WorkflowEnum.STEP_ID_BBT) is False

    def test_can_approve_with_secret(self, special_context: UserPermissionContext):
        """Test can_approve returns True with secret permission."""
        policy = WorkflowPolicy(special_context)
        assert policy.can_approve(WorkflowEnum.STEP_ID_TRUONG_PHONG, use_secret=True) is True
        assert policy.can_approve(WorkflowEnum.STEP_ID_BBT, use_secret=True) is True

    def test_can_reject_truong_phong_step(self, truong_phong_context: UserPermissionContext):
        """Test can_reject returns True for TRUONG_PHONG step."""
        policy = WorkflowPolicy(truong_phong_context)
        assert policy.can_reject(WorkflowEnum.STEP_ID_TRUONG_PHONG) is True

    def test_can_reject_wrong_step(self, truong_phong_context: UserPermissionContext):
        """Test can_reject returns False for wrong step."""
        policy = WorkflowPolicy(truong_phong_context)
        assert policy.can_reject(WorkflowEnum.STEP_ID_BBT) is False

    def test_can_reject_with_secret(self, special_context: UserPermissionContext):
        """Test can_reject returns True with secret permission."""
        policy = WorkflowPolicy(special_context)
        assert policy.can_reject(WorkflowEnum.STEP_ID_TRUONG_PHONG, use_secret=True) is True
        assert policy.can_reject(WorkflowEnum.STEP_ID_BBT, use_secret=True) is True

    def test_can_approve_delete_truong_phong_step(self, truong_phong_context: UserPermissionContext):
        """Test can_approve_delete returns True for TRUONG_PHONG step."""
        policy = WorkflowPolicy(truong_phong_context)
        assert policy.can_approve_delete(WorkflowEnum.STEP_ID_TRUONG_PHONG) is True

    def test_can_approve_delete_wrong_step(self, truong_phong_context: UserPermissionContext):
        """Test can_approve_delete returns False for wrong step."""
        policy = WorkflowPolicy(truong_phong_context)
        assert policy.can_approve_delete(WorkflowEnum.STEP_ID_BBT) is False

    def test_can_approve_delete_with_secret(self, special_context: UserPermissionContext):
        """Test can_approve_delete returns True with secret permission."""
        policy = WorkflowPolicy(special_context)
        assert policy.can_approve_delete(WorkflowEnum.STEP_ID_TRUONG_PHONG, use_secret=True) is True
        assert policy.can_approve_delete(WorkflowEnum.STEP_ID_BBT, use_secret=True) is True

    def test_invalid_step_id(self, truong_phong_context: UserPermissionContext):
        """Test behavior with invalid step_id."""
        policy = WorkflowPolicy(truong_phong_context)
        assert policy.can_approve(999) is False
        assert policy.can_reject(999) is False
        assert policy.can_approve_delete(999) is False


class TestDepartmentPolicy:
    """Test suite for DepartmentPolicy."""

    @pytest.fixture
    def department_context(self) -> UserPermissionContext:
        """Context with department scope."""
        return UserPermissionContext(
            profile_id=42,
            user_id=1,
            roles=[RoleContext(code="TRUONG_PHONG", name="Trưởng phòng", level=30)],
            permissions=[],
            scopes={"department_ids": [10, 20, 30]},
        )

    @pytest.fixture
    def admin_context(self) -> UserPermissionContext:
        """Context with view.all permission."""
        return UserPermissionContext(
            profile_id=99,
            user_id=2,
            roles=[RoleContext(code="TRINH_THI_LE", name="Ban Hành chính", level=50)],
            permissions=[
                PermissionDTO(code="collaborator.view.all", resource="collaborator", action="view", scope="all"),
            ],
            scopes={},
        )

    def test_can_view_with_all_permission(self, admin_context: UserPermissionContext):
        """Test can_view returns True with view.all permission."""
        policy = DepartmentPolicy(admin_context)
        assert policy.can_view(10) is True
        assert policy.can_view(999) is True

    def test_can_view_in_scope(self, department_context: UserPermissionContext):
        """Test can_view returns True for department in scope."""
        policy = DepartmentPolicy(department_context)
        assert policy.can_view(10) is True
        assert policy.can_view(20) is True
        assert policy.can_view(30) is True

    def test_can_view_out_of_scope(self, department_context: UserPermissionContext):
        """Test can_view returns False for department out of scope."""
        policy = DepartmentPolicy(department_context)
        assert policy.can_view(999) is False

    def test_can_view_none_department(self, department_context: UserPermissionContext):
        """Test can_view returns False for None department."""
        policy = DepartmentPolicy(department_context)
        assert policy.can_view(None) is False

    def test_can_manage_in_scope(self, department_context: UserPermissionContext):
        """Test can_manage returns True for department in scope."""
        policy = DepartmentPolicy(department_context)
        assert policy.can_manage(10) is True
        assert policy.can_manage(20) is True
        assert policy.can_manage(30) is True

    def test_can_manage_out_of_scope(self, department_context: UserPermissionContext):
        """Test can_manage returns False for department out of scope."""
        policy = DepartmentPolicy(department_context)
        assert policy.can_manage(999) is False

    def test_can_manage_none_department(self, department_context: UserPermissionContext):
        """Test can_manage returns False for None department."""
        policy = DepartmentPolicy(department_context)
        assert policy.can_manage(None) is False


class TestAuthorizationPolicies:
    """Test suite for AuthorizationPolicies wrapper."""

    @pytest.fixture
    def mock_context(self) -> UserPermissionContext:
        """Create a mock UserPermissionContext."""
        return UserPermissionContext(
            profile_id=42,
            user_id=1,
            roles=[RoleContext(code="ANYONE", name="Người đề xuất", level=10)],
            permissions=[],
            scopes={},
        )

    def test_init(self, mock_context: UserPermissionContext):
        """Test AuthorizationPolicies initialization."""
        policies = AuthorizationPolicies(mock_context)
        
        assert policies.context == mock_context
        assert isinstance(policies.collaborator, CollaboratorPolicy)
        assert isinstance(policies.workflow, WorkflowPolicy)
        assert isinstance(policies.department, DepartmentPolicy)
        
        # All policies should share the same context
        assert policies.collaborator.context == mock_context
        assert policies.workflow.context == mock_context
        assert policies.department.context == mock_context

    def test_policy_integration(self, mock_context: UserPermissionContext):
        """Test that policies work together correctly."""
        # Add some permissions to context
        mock_context.permissions = [
            PermissionDTO(code="collaborator.create", resource="collaborator", action="create"),
            PermissionDTO(code="workflow.approve.step_truong_phong", resource="workflow", action="approve", scope="step_truong_phong"),
        ]
        
        policies = AuthorizationPolicies(mock_context)
        
        # Test collaborator policy
        assert policies.collaborator.can_create() is True
        
        # Test workflow policy
        assert policies.workflow.can_approve(WorkflowEnum.STEP_ID_TRUONG_PHONG) is True
        assert policies.workflow.can_approve(WorkflowEnum.STEP_ID_BBT) is False
