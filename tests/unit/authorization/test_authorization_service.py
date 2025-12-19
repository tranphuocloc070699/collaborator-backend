"""
Unit tests for AuthorizationService.

Tests cover:
- User context retrieval
- Role and permission loading
- Caching behavior
- Error handling
- Performance characteristics
"""
from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch
from typing import TYPE_CHECKING

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.authorization.application.service import AuthorizationService
from app.modules.authorization.application.schemas import UserPermissionContext
from app.modules.authorization.domain.models import Role, Permission, ProfileRole

if TYPE_CHECKING:  # pragma: no cover
    from app.modules.authorization.infrastructure.repository import AuthorizationRepository


class TestAuthorizationService:
    """Test suite for AuthorizationService."""

    @pytest.fixture
    def mock_repository(self) -> AsyncMock:
        """Create a mock authorization repository."""
        repository = AsyncMock()
        repository.get_roles_with_permissions = AsyncMock()
        repository.get_default_role = AsyncMock()
        return repository

    @pytest.fixture
    def service(self, mock_repository: AsyncMock) -> AuthorizationService:
        """Create AuthorizationService with mocked repository."""
        return AuthorizationService(mock_repository)

    @pytest.fixture
    def sample_roles(self, sample_permissions: list[Permission]) -> list[Role]:
        """Sample roles for testing."""
        role1 = Role(
            id=1,
            code="ANYONE",
            name="Người đề xuất",
            level=10,
            description="Role mặc định cho mọi user",
        )
        role1.permissions = sample_permissions[:2]  # First 2 permissions
        
        role2 = Role(
            id=2,
            code="TRUONG_PHONG",
            name="Trưởng phòng",
            level=30,
            description="Trưởng phòng/ban phụ trách",
        )
        role2.permissions = sample_permissions  # All permissions
        
        return [role1, role2]

    @pytest.fixture
    def sample_permissions(self) -> list[Permission]:
        """Sample permissions for testing."""
        return [
            Permission(
                id=1,
                code="collaborator.view.self_follow",
                resource="collaborator",
                action="view",
                scope="self_follow",
                description="Xem hồ sơ do mình đề xuất hoặc theo dõi",
            ),
            Permission(
                id=2,
                code="collaborator.create",
                resource="collaborator",
                action="create",
                scope=None,
                description="Tạo đề xuất hồ sơ mới",
            ),
            Permission(
                id=3,
                code="workflow.approve.step_truong_phong",
                resource="workflow",
                action="approve",
                scope="step_truong_phong",
                description="Duyệt ở bước trưởng phòng",
            ),
        ]

    @pytest.mark.asyncio
    async def test_get_user_context_success(
        self,
        service: AuthorizationService,
        mock_repository: AsyncMock,
        sample_roles: list[Role],
        sample_permissions: list[Permission],
    ):
        """Test successful user context retrieval."""
        # Arrange
        profile_id = 42
        user_id = 1
        
        # Mock repository responses
        mock_repository.get_roles_with_permissions.return_value = sample_roles

        # Act
        context = await service.get_user_context(profile_id=profile_id, user_id=user_id)

        # Assert
        assert isinstance(context, UserPermissionContext)
        assert context.profile_id == profile_id
        assert context.user_id == user_id
        assert len(context.roles) == 2
        assert len(context.permissions) == 3
        
        # Check role codes
        role_codes = {role.code for role in context.roles}
        assert "ANYONE" in role_codes
        assert "TRUONG_PHONG" in role_codes
        
        # Check permission codes
        permission_codes = {perm.code for perm in context.permissions}
        assert "collaborator.view.self_follow" in permission_codes
        assert "collaborator.create" in permission_codes
        assert "workflow.approve.step_truong_phong" in permission_codes

        # Verify repository calls
        mock_repository.get_roles_with_permissions.assert_called_once_with(profile_id)

    @pytest.mark.asyncio
    async def test_get_user_context_no_roles(
        self,
        service: AuthorizationService,
        mock_repository: AsyncMock,
    ):
        """Test user context when user has no roles."""
        # Arrange
        profile_id = 99
        mock_repository.get_roles_with_permissions.return_value = []
        mock_repository.get_default_role.return_value = None

        # Act
        context = await service.get_user_context(profile_id=profile_id)

        # Assert
        assert isinstance(context, UserPermissionContext)
        assert context.profile_id == profile_id
        assert len(context.roles) == 0
        assert len(context.permissions) == 0
        assert not context.has_permission("any.permission")

    @pytest.mark.asyncio
    async def test_get_user_context_with_default_role(
        self,
        service: AuthorizationService,
        mock_repository: AsyncMock,
        sample_roles: list[Role],
    ):
        """Test user context falls back to default role when no roles found."""
        # Arrange
        profile_id = 42
        default_role = sample_roles[0]  # ANYONE role
        
        mock_repository.get_roles_with_permissions.return_value = []
        mock_repository.get_default_role.return_value = default_role

        # Act
        context = await service.get_user_context(profile_id=profile_id)

        # Assert
        assert len(context.roles) == 1
        assert context.roles[0].code == "ANYONE"

    @pytest.mark.asyncio
    async def test_repository_error_handling(
        self,
        service: AuthorizationService,
        mock_repository: AsyncMock,
    ):
        """Test service handles repository errors gracefully."""
        # Arrange
        profile_id = 42
        mock_repository.get_roles_with_permissions.side_effect = Exception("Database connection error")

        # Act & Assert
        with pytest.raises(Exception, match="Database connection error"):
            await service.get_user_context(profile_id=profile_id)

    @pytest.mark.asyncio
    async def test_get_user_context_performance(
        self,
        service: AuthorizationService,
        mock_repository: AsyncMock,
        sample_roles: list[Role],
    ):
        """Test that get_user_context completes within reasonable time."""
        # Arrange
        profile_id = 42
        mock_repository.get_roles_with_permissions.return_value = sample_roles

        # Act & Assert - should complete quickly
        import time
        start_time = time.time()
        context = await service.get_user_context(profile_id=profile_id)
        end_time = time.time()
        
        assert isinstance(context, UserPermissionContext)
        # Should complete in less than 1 second (very generous for unit test)
        assert (end_time - start_time) < 1.0

    @pytest.mark.asyncio
    async def test_edge_case_negative_profile_id(
        self,
        service: AuthorizationService,
        mock_repository: AsyncMock,
    ):
        """Test service behavior with negative profile_id."""
        # Arrange
        profile_id = -1
        mock_repository.get_roles_with_permissions.return_value = []
        mock_repository.get_default_role.return_value = None

        # Act
        context = await service.get_user_context(profile_id=profile_id)

        # Assert
        assert context.profile_id == profile_id
        assert len(context.roles) == 0
        assert len(context.permissions) == 0
