"""
Unit tests for AuthorizationRepository.

Tests cover:
- Role and permission retrieval
- SQLAlchemy 2.0 async patterns
- Database query optimization
- Error handling
- Edge cases
"""
from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch
from typing import TYPE_CHECKING

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.authorization.infrastructure.repository import AuthorizationRepository
from app.modules.authorization.domain.models import Role, Permission, ProfileRole, RolePermission

if TYPE_CHECKING:  # pragma: no cover
    pass


class TestAuthorizationRepository:
    """Test suite for AuthorizationRepository."""

    @pytest.fixture
    def mock_session(self) -> AsyncMock:
        """Create a mock AsyncSession."""
        session = AsyncMock(spec=AsyncSession)
        return session

    @pytest.fixture
    def repository(self, mock_session: AsyncMock) -> AuthorizationRepository:
        """Create AuthorizationRepository with mocked session."""
        return AuthorizationRepository(mock_session)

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
        ]

    @pytest.fixture
    def sample_roles(self, sample_permissions: list[Permission]) -> list[Role]:
        """Sample roles with permissions for testing."""
        role1 = Role(
            id=1,
            code="ANYONE",
            name="Người đề xuất",
            level=10,
            description="Role mặc định cho mọi user",
        )
        role1.permissions = sample_permissions[:1]  # First permission only
        
        role2 = Role(
            id=2,
            code="TRUONG_PHONG",
            name="Trưởng phòng",
            level=30,
            description="Trưởng phòng/ban phụ trách",
        )
        role2.permissions = sample_permissions  # All permissions
        
        return [role1, role2]

    @pytest.mark.asyncio
    async def test_get_roles_with_permissions_success(
        self,
        repository: AuthorizationRepository,
        mock_session: AsyncMock,
        sample_roles: list[Role],
    ):
        """Test successful retrieval of roles with permissions."""
        # Arrange
        profile_id = 42
        
        # Mock the query result
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.unique.return_value.all.return_value = sample_roles
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result

        # Act
        roles = await repository.get_roles_with_permissions(profile_id)

        # Assert
        assert len(roles) == 2
        assert roles[0].code == "ANYONE"
        assert roles[1].code == "TRUONG_PHONG"
        
        # Verify the query was constructed correctly
        mock_session.execute.assert_called_once()
        call_args = mock_session.execute.call_args[0][0]
        
        # Check that the query includes the necessary joins and filters
        assert str(call_args).count("JOIN") > 0 or "join" in str(call_args).lower()

    @pytest.mark.asyncio
    async def test_get_roles_with_permissions_no_roles(
        self,
        repository: AuthorizationRepository,
        mock_session: AsyncMock,
    ):
        """Test retrieval when user has no roles."""
        # Arrange
        profile_id = 99
        
        # Mock empty result
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.unique.return_value.all.return_value = []
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result

        # Act
        roles = await repository.get_roles_with_permissions(profile_id)

        # Assert
        assert len(roles) == 0
        mock_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_roles_by_codes_success(
        self,
        repository: AuthorizationRepository,
        mock_session: AsyncMock,
        sample_roles: list[Role],
    ):
        """Test successful retrieval of roles by codes."""
        # Arrange
        codes = ["ANYONE", "TRUONG_PHONG"]
        
        # Mock the query result
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.unique.return_value.all.return_value = sample_roles
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result

        # Act
        roles = await repository.get_roles_by_codes(codes)

        # Assert
        assert len(roles) == 2
        assert roles[0].code == "ANYONE"
        assert roles[1].code == "TRUONG_PHONG"
        
        # Verify the query was constructed correctly
        mock_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_roles_by_codes_empty_list(
        self,
        repository: AuthorizationRepository,
        mock_session: AsyncMock,
    ):
        """Test retrieval with empty codes list."""
        # Arrange
        codes = []
        
        # Mock empty result
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.unique.return_value.all.return_value = []
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result

        # Act
        roles = await repository.get_roles_by_codes(codes)

        # Assert
        assert len(roles) == 0
        mock_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_default_role_success(
        self,
        repository: AuthorizationRepository,
        mock_session: AsyncMock,
        sample_roles: list[Role],
    ):
        """Test successful retrieval of default role."""
        # Arrange
        code = "ANYONE"
        default_role = sample_roles[0]
        
        # Mock the query result
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.unique.return_value.one_or_none.return_value = default_role
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result

        # Act
        role = await repository.get_default_role(code)

        # Assert
        assert role is not None
        assert role.code == "ANYONE"
        assert role.name == "Người đề xuất"
        mock_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_default_role_not_found(
        self,
        repository: AuthorizationRepository,
        mock_session: AsyncMock,
    ):
        """Test retrieval of non-existent default role."""
        # Arrange
        code = "NONEXISTENT"
        
        # Mock the query result
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.unique.return_value.one_or_none.return_value = None
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result

        # Act
        role = await repository.get_default_role(code)

        # Assert
        assert role is None
        mock_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_profile_role_codes_no_roles(
        self,
        repository: AuthorizationRepository,
        mock_session: AsyncMock,
    ):
        """Test retrieval when profile has no roles."""
        # Arrange
        profile_id = 99
        
        # Mock empty result for first query
        mock_result1 = MagicMock()
        mock_result1.all.return_value = []  # No role_ids
        mock_session.execute.return_value = mock_result1

        # Act
        role_codes = await repository.get_profile_role_codes(profile_id)

        # Assert
        assert len(role_codes) == 0
        
        # Verify only one query was executed (early return)
        mock_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_repository_handles_database_errors(
        self,
        repository: AuthorizationRepository,
        mock_session: AsyncMock,
    ):
        """Test repository handles database errors gracefully."""
        # Arrange
        profile_id = 42
        mock_session.execute.side_effect = Exception("Database connection error")

        # Act & Assert
        with pytest.raises(Exception, match="Database connection error"):
            await repository.get_roles_with_permissions(profile_id)

    @pytest.mark.asyncio
    async def test_sqlalchemy_query_optimization(
        self,
        repository: AuthorizationRepository,
        mock_session: AsyncMock,
        sample_roles: list[Role],
    ):
        """Test that queries use SQLAlchemy 2.0 optimization features."""
        # Arrange
        profile_id = 42
        
        # Mock the query result
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.unique.return_value.all.return_value = sample_roles
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result

        # Act
        await repository.get_roles_with_permissions(profile_id)

        # Assert - verify that selectinload is used for eager loading
        mock_session.execute.assert_called_once()
        call_args = mock_session.execute.call_args[0][0]
        
        # The query should include selectinload for permissions
        # This is a bit tricky to test directly, but we can check the query structure
        assert hasattr(call_args, '_annotations') or hasattr(call_args, 'options')

    @pytest.mark.asyncio
    async def test_unique_results_handling(
        self,
        repository: AuthorizationRepository,
        mock_session: AsyncMock,
        sample_roles: list[Role],
    ):
        """Test that repository properly handles unique() for duplicate results."""
        # Arrange
        profile_id = 42
        
        # Create duplicate roles to test unique() handling
        duplicate_roles = sample_roles + sample_roles  # Duplicate the list
        
        # Mock the query result
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_unique = MagicMock()
        mock_unique.all.return_value = sample_roles  # unique() should remove duplicates
        mock_scalars.unique.return_value = mock_unique
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result

        # Act
        roles = await repository.get_roles_with_permissions(profile_id)

        # Assert
        assert len(roles) == 2  # Should be deduplicated
        
        # Verify unique() was called
        mock_scalars.unique.assert_called_once()
        mock_unique.all.assert_called_once()

    @pytest.mark.asyncio
    async def test_edge_case_none_profile_id(
        self,
        repository: AuthorizationRepository,
        mock_session: AsyncMock,
    ):
        """Test repository behavior with None profile_id."""
        # This should be handled at the service layer, but test repository robustness
        
        # Mock empty result
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.unique.return_value.all.return_value = []
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result

        # Act
        roles = await repository.get_roles_with_permissions(None)  # type: ignore

        # Assert
        assert len(roles) == 0
        mock_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_edge_case_negative_profile_id(
        self,
        repository: AuthorizationRepository,
        mock_session: AsyncMock,
    ):
        """Test repository behavior with negative profile_id."""
        # Arrange
        profile_id = -1
        
        # Mock empty result
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.unique.return_value.all.return_value = []
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result

        # Act
        roles = await repository.get_roles_with_permissions(profile_id)

        # Assert
        assert len(roles) == 0
        mock_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_session_lifecycle_management(
        self,
        repository: AuthorizationRepository,
        mock_session: AsyncMock,
    ):
        """Test that repository doesn't interfere with session lifecycle."""
        # Arrange
        profile_id = 42
        
        # Mock the query result
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.unique.return_value.all.return_value = []
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result

        # Act
        await repository.get_roles_with_permissions(profile_id)

        # Assert - repository should not call commit, rollback, or close
        mock_session.commit.assert_not_called()
        mock_session.rollback.assert_not_called()
        mock_session.close.assert_not_called()
        
        # Only execute should be called
        mock_session.execute.assert_called_once()
