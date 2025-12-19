"""
Unit tests for Authorization Schemas.

Tests cover:
- Pydantic v2 model validation
- UserPermissionContext functionality
- PermissionDTO and RoleContext validation
- Edge cases and error handling
- Serialization/deserialization
"""
from __future__ import annotations

from typing import Any, Dict, List

import pytest
from pydantic import ValidationError

from app.modules.authorization.application.schemas import (
    PermissionDTO,
    RoleContext,
    UserPermissionContext,
)


class TestPermissionDTO:
    """Test suite for PermissionDTO."""

    def test_permission_dto_minimal(self):
        """Test PermissionDTO with minimal required fields."""
        # Arrange & Act
        permission = PermissionDTO(
            code="collaborator.create",
            resource="collaborator",
            action="create",
        )

        # Assert
        assert permission.code == "collaborator.create"
        assert permission.resource == "collaborator"
        assert permission.action == "create"
        assert permission.scope is None
        assert permission.description is None
        assert permission.metadata is None

    def test_permission_dto_full(self):
        """Test PermissionDTO with all fields."""
        # Arrange & Act
        permission = PermissionDTO(
            code="collaborator.view.self_follow",
            resource="collaborator",
            action="view",
            scope="self_follow",
            description="Xem hồ sơ do mình đề xuất hoặc theo dõi",
            metadata={"category": "basic", "level": 1},
        )

        # Assert
        assert permission.code == "collaborator.view.self_follow"
        assert permission.resource == "collaborator"
        assert permission.action == "view"
        assert permission.scope == "self_follow"
        assert permission.description == "Xem hồ sơ do mình đề xuất hoặc theo dõi"
        assert permission.metadata == {"category": "basic", "level": 1}

    def test_permission_dto_validation_missing_required(self):
        """Test PermissionDTO validation with missing required fields."""
        # Act & Assert
        with pytest.raises(ValidationError) as exc_info:
            PermissionDTO(code="test")  # Missing resource and action

        errors = exc_info.value.errors()
        assert len(errors) == 2
        assert any(error["loc"] == ("resource",) for error in errors)
        assert any(error["loc"] == ("action",) for error in errors)

    def test_permission_dto_serialization(self):
        """Test PermissionDTO serialization to dict."""
        # Arrange
        permission = PermissionDTO(
            code="test.permission",
            resource="test",
            action="permission",
            scope="test_scope",
            description="Test permission",
            metadata={"key": "value"},
        )

        # Act
        data = permission.model_dump()

        # Assert
        expected = {
            "code": "test.permission",
            "resource": "test",
            "action": "permission",
            "scope": "test_scope",
            "description": "Test permission",
            "metadata": {"key": "value"},
        }
        assert data == expected

    def test_permission_dto_deserialization(self):
        """Test PermissionDTO deserialization from dict."""
        # Arrange
        data = {
            "code": "test.permission",
            "resource": "test",
            "action": "permission",
            "scope": "test_scope",
            "description": "Test permission",
            "metadata": {"key": "value"},
        }

        # Act
        permission = PermissionDTO(**data)

        # Assert
        assert permission.code == "test.permission"
        assert permission.resource == "test"
        assert permission.action == "permission"
        assert permission.scope == "test_scope"
        assert permission.description == "Test permission"
        assert permission.metadata == {"key": "value"}


class TestRoleContext:
    """Test suite for RoleContext."""

    def test_role_context_minimal(self):
        """Test RoleContext with minimal required fields."""
        # Arrange & Act
        role = RoleContext(
            code="ANYONE",
            name="Người đề xuất",
        )

        # Assert
        assert role.code == "ANYONE"
        assert role.name == "Người đề xuất"
        assert role.level is None
        assert role.description is None
        assert role.metadata is None

    def test_role_context_full(self):
        """Test RoleContext with all fields."""
        # Arrange & Act
        role = RoleContext(
            code="TRUONG_PHONG",
            name="Trưởng phòng",
            level=30,
            description="Trưởng phòng/ban phụ trách",
            metadata={"department_scope": True, "workflow_level": 2},
        )

        # Assert
        assert role.code == "TRUONG_PHONG"
        assert role.name == "Trưởng phòng"
        assert role.level == 30
        assert role.description == "Trưởng phòng/ban phụ trách"
        assert role.metadata == {"department_scope": True, "workflow_level": 2}

    def test_role_context_validation_missing_required(self):
        """Test RoleContext validation with missing required fields."""
        # Act & Assert
        with pytest.raises(ValidationError) as exc_info:
            RoleContext(code="TEST")  # Missing name

        errors = exc_info.value.errors()
        assert len(errors) == 1
        assert errors[0]["loc"] == ("name",)

    def test_role_context_serialization(self):
        """Test RoleContext serialization to dict."""
        # Arrange
        role = RoleContext(
            code="TEST_ROLE",
            name="Test Role",
            level=50,
            description="Test role description",
            metadata={"test": True},
        )

        # Act
        data = role.model_dump()

        # Assert
        expected = {
            "code": "TEST_ROLE",
            "name": "Test Role",
            "level": 50,
            "description": "Test role description",
            "metadata": {"test": True},
        }
        assert data == expected


class TestUserPermissionContext:
    """Test suite for UserPermissionContext."""

    @pytest.fixture
    def sample_permissions(self) -> List[PermissionDTO]:
        """Sample permissions for testing."""
        return [
            PermissionDTO(
                code="collaborator.create",
                resource="collaborator",
                action="create",
            ),
            PermissionDTO(
                code="collaborator.view.self_follow",
                resource="collaborator",
                action="view",
                scope="self_follow",
            ),
            PermissionDTO(
                code="workflow.approve.step_truong_phong",
                resource="workflow",
                action="approve",
                scope="step_truong_phong",
            ),
        ]

    @pytest.fixture
    def sample_roles(self) -> List[RoleContext]:
        """Sample roles for testing."""
        return [
            RoleContext(
                code="ANYONE",
                name="Người đề xuất",
                level=10,
            ),
            RoleContext(
                code="TRUONG_PHONG",
                name="Trưởng phòng",
                level=30,
            ),
        ]

    def test_user_permission_context_minimal(self):
        """Test UserPermissionContext with minimal required fields."""
        # Arrange & Act
        context = UserPermissionContext(
            user_id=1,
            profile_id=42,
        )

        # Assert
        assert context.user_id == 1
        assert context.profile_id == 42
        assert context.roles == []
        assert context.permissions == []
        assert context.scopes == {}

    def test_user_permission_context_full(
        self,
        sample_roles: List[RoleContext],
        sample_permissions: List[PermissionDTO],
    ):
        """Test UserPermissionContext with all fields."""
        # Arrange
        scopes = {
            "collaborator_visibility": ["self", "follow", "department"],
            "department_ids": [10, 20, 30],
        }

        # Act
        context = UserPermissionContext(
            user_id=1,
            profile_id=42,
            roles=sample_roles,
            permissions=sample_permissions,
            scopes=scopes,
        )

        # Assert
        assert context.user_id == 1
        assert context.profile_id == 42
        assert len(context.roles) == 2
        assert len(context.permissions) == 3
        assert context.scopes == scopes

    def test_user_permission_context_none_user_id(self):
        """Test UserPermissionContext with None user_id."""
        # Arrange & Act
        context = UserPermissionContext(
            user_id=None,
            profile_id=42,
        )

        # Assert
        assert context.user_id is None
        assert context.profile_id == 42

    def test_user_permission_context_validation_missing_profile_id(self):
        """Test UserPermissionContext validation with missing profile_id."""
        # Act & Assert
        with pytest.raises(ValidationError) as exc_info:
            UserPermissionContext(user_id=1)  # Missing profile_id

        errors = exc_info.value.errors()
        assert len(errors) == 1
        assert errors[0]["loc"] == ("profile_id",)

    def test_has_permission_true(self, sample_permissions: List[PermissionDTO]):
        """Test has_permission returns True for existing permission."""
        # Arrange
        context = UserPermissionContext(
            user_id=1,
            profile_id=42,
            permissions=sample_permissions,
        )

        # Act & Assert
        assert context.has_permission("collaborator.create") is True
        assert context.has_permission("collaborator.view.self_follow") is True
        assert context.has_permission("workflow.approve.step_truong_phong") is True

    def test_has_permission_false(self, sample_permissions: List[PermissionDTO]):
        """Test has_permission returns False for non-existing permission."""
        # Arrange
        context = UserPermissionContext(
            user_id=1,
            profile_id=42,
            permissions=sample_permissions,
        )

        # Act & Assert
        assert context.has_permission("nonexistent.permission") is False
        assert context.has_permission("collaborator.delete.execute_any") is False

    def test_has_permission_empty_permissions(self):
        """Test has_permission with empty permissions list."""
        # Arrange
        context = UserPermissionContext(
            user_id=1,
            profile_id=42,
            permissions=[],
        )

        # Act & Assert
        assert context.has_permission("any.permission") is False

    def test_list_permission_codes(self, sample_permissions: List[PermissionDTO]):
        """Test list_permission_codes returns correct codes."""
        # Arrange
        context = UserPermissionContext(
            user_id=1,
            profile_id=42,
            permissions=sample_permissions,
        )

        # Act
        codes = context.list_permission_codes()

        # Assert
        expected_codes = [
            "collaborator.create",
            "collaborator.view.self_follow",
            "workflow.approve.step_truong_phong",
        ]
        assert codes == expected_codes

    def test_list_permission_codes_empty(self):
        """Test list_permission_codes with empty permissions."""
        # Arrange
        context = UserPermissionContext(
            user_id=1,
            profile_id=42,
            permissions=[],
        )

        # Act
        codes = context.list_permission_codes()

        # Assert
        assert codes == []

    def test_user_permission_context_serialization(
        self,
        sample_roles: List[RoleContext],
        sample_permissions: List[PermissionDTO],
    ):
        """Test UserPermissionContext serialization to dict."""
        # Arrange
        scopes = {"department_ids": [10, 20]}
        context = UserPermissionContext(
            user_id=1,
            profile_id=42,
            roles=sample_roles,
            permissions=sample_permissions,
            scopes=scopes,
        )

        # Act
        data = context.model_dump()

        # Assert
        assert data["user_id"] == 1
        assert data["profile_id"] == 42
        assert len(data["roles"]) == 2
        assert len(data["permissions"]) == 3
        assert data["scopes"] == scopes

    def test_user_permission_context_deserialization(self):
        """Test UserPermissionContext deserialization from dict."""
        # Arrange
        data = {
            "user_id": 1,
            "profile_id": 42,
            "roles": [
                {
                    "code": "ANYONE",
                    "name": "Người đề xuất",
                    "level": 10,
                    "description": None,
                    "metadata": None,
                }
            ],
            "permissions": [
                {
                    "code": "collaborator.create",
                    "resource": "collaborator",
                    "action": "create",
                    "scope": None,
                    "description": None,
                    "metadata": None,
                }
            ],
            "scopes": {"department_ids": [10, 20]},
        }

        # Act
        context = UserPermissionContext(**data)

        # Assert
        assert context.user_id == 1
        assert context.profile_id == 42
        assert len(context.roles) == 1
        assert context.roles[0].code == "ANYONE"
        assert len(context.permissions) == 1
        assert context.permissions[0].code == "collaborator.create"
        assert context.scopes == {"department_ids": [10, 20]}

    def test_user_permission_context_json_serialization(
        self,
        sample_roles: List[RoleContext],
        sample_permissions: List[PermissionDTO],
    ):
        """Test UserPermissionContext JSON serialization."""
        # Arrange
        context = UserPermissionContext(
            user_id=1,
            profile_id=42,
            roles=sample_roles,
            permissions=sample_permissions,
            scopes={"test": [1, 2, 3]},
        )

        # Act
        json_str = context.model_dump_json()

        # Assert
        assert isinstance(json_str, str)
        assert "user_id" in json_str
        assert "profile_id" in json_str
        assert "roles" in json_str
        assert "permissions" in json_str
        assert "scopes" in json_str

    def test_user_permission_context_json_deserialization(self):
        """Test UserPermissionContext JSON deserialization."""
        # Arrange
        json_str = '''
        {
            "user_id": 1,
            "profile_id": 42,
            "roles": [
                {
                    "code": "ANYONE",
                    "name": "Người đề xuất",
                    "level": 10,
                    "description": null,
                    "metadata": null
                }
            ],
            "permissions": [
                {
                    "code": "collaborator.create",
                    "resource": "collaborator",
                    "action": "create",
                    "scope": null,
                    "description": null,
                    "metadata": null
                }
            ],
            "scopes": {"department_ids": [10, 20]}
        }
        '''

        # Act
        context = UserPermissionContext.model_validate_json(json_str)

        # Assert
        assert context.user_id == 1
        assert context.profile_id == 42
        assert len(context.roles) == 1
        assert context.roles[0].code == "ANYONE"
        assert len(context.permissions) == 1
        assert context.permissions[0].code == "collaborator.create"
        assert context.scopes == {"department_ids": [10, 20]}

    def test_user_permission_context_edge_cases(self):
        """Test UserPermissionContext edge cases."""
        # Test with negative profile_id
        context1 = UserPermissionContext(user_id=-1, profile_id=-1)
        assert context1.user_id == -1
        assert context1.profile_id == -1

        # Test with large numbers
        context2 = UserPermissionContext(user_id=999999, profile_id=999999)
        assert context2.user_id == 999999
        assert context2.profile_id == 999999

        # Test with complex scopes
        complex_scopes = {
            "nested": {"key": {"deep": ["value1", "value2"]}},
            "list_of_dicts": [{"id": 1}, {"id": 2}],
            "mixed_types": ["string", 123, True, None],
        }
        context3 = UserPermissionContext(
            user_id=1,
            profile_id=42,
            scopes=complex_scopes,
        )
        assert context3.scopes == complex_scopes

    def test_pydantic_v2_features(self):
        """Test Pydantic v2 specific features."""
        # Test model_validate (Pydantic v2 method)
        data = {"user_id": 1, "profile_id": 42}
        context = UserPermissionContext.model_validate(data)
        assert context.user_id == 1
        assert context.profile_id == 42

        # Test model_dump (Pydantic v2 method)
        dumped = context.model_dump()
        assert dumped["user_id"] == 1
        assert dumped["profile_id"] == 42

        # Test model_dump with exclude
        dumped_excluded = context.model_dump(exclude={"user_id"})
        assert "user_id" not in dumped_excluded
        assert "profile_id" in dumped_excluded

        # Test model_dump with include
        dumped_included = context.model_dump(include={"profile_id"})
        assert "user_id" not in dumped_included
        assert "profile_id" in dumped_included
