"""
Integration tests for Authorization Dependencies.

Tests cover:
- FastAPI dependency injection
- Authorization middleware integration
- requires_permission decorator
- Context propagation through request lifecycle
- Feature flag behavior
"""
from __future__ import annotations

import os
from unittest.mock import AsyncMock, MagicMock, patch
from typing import TYPE_CHECKING

import pytest
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.testclient import TestClient

from app.depends.authorization import (
    get_authorization_service,
    get_current_permission_context,
    get_authorization_policies,
    requires_permission,
    build_authorization_service,
)
from app.modules.authorization.application.schemas import UserPermissionContext, RoleContext, PermissionDTO
from app.modules.authorization.application.service import AuthorizationService
from app.modules.authorization.application.policies import AuthorizationPolicies
from app.modules.profile.domain.models import Profile
from cores.interface.index import CheckPermissionResult

if TYPE_CHECKING:  # pragma: no cover
    pass


class TestAuthorizationDependencies:
    """Test suite for Authorization Dependencies."""

    @pytest.fixture
    def mock_profile(self) -> Profile:
        """Create a mock Profile."""
        profile = MagicMock(spec=Profile)
        profile.id = 42
        profile.full_name = "Test User"
        profile.email = "test@example.com"
        return profile

    @pytest.fixture
    def mock_permission_context(self) -> UserPermissionContext:
        """Create a mock UserPermissionContext."""
        return UserPermissionContext(
            profile_id=42,
            user_id=1,
            roles=[
                RoleContext(code="ANYONE", name="Người đề xuất", level=10),
                RoleContext(code="TRUONG_PHONG", name="Trưởng phòng", level=30),
            ],
            permissions=[
                PermissionDTO(code="collaborator.create", resource="collaborator", action="create"),
                PermissionDTO(code="collaborator.view.self_follow", resource="collaborator", action="view", scope="self_follow"),
                PermissionDTO(code="workflow.approve.step_truong_phong", resource="workflow", action="approve", scope="step_truong_phong"),
            ],
            scopes={
                "collaborator_visibility": ["self", "follow", "department"],
                "department_ids": [10, 20, 30],
            },
        )

    @pytest.fixture
    def mock_authorization_service(self, mock_permission_context: UserPermissionContext) -> AsyncMock:
        """Create a mock AuthorizationService."""
        service = AsyncMock(spec=AuthorizationService)
        service.get_user_context.return_value = mock_permission_context
        return service

    @pytest.fixture
    def mock_uow(self, mock_authorization_service: AsyncMock) -> MagicMock:
        """Create a mock UnitOfWork."""
        uow = MagicMock()
        uow.authorization_repository = MagicMock()
        return uow

    def test_build_authorization_service(self, mock_uow: MagicMock):
        """Test build_authorization_service creates service correctly."""
        # Act
        service = build_authorization_service(mock_uow)

        # Assert
        assert isinstance(service, AuthorizationService)
        assert service._repository == mock_uow.authorization_repository

    @pytest.mark.asyncio
    async def test_get_authorization_service(self, mock_uow: MagicMock):
        """Test get_authorization_service dependency."""
        # Act
        service = await get_authorization_service(mock_uow)

        # Assert
        assert isinstance(service, AuthorizationService)

    @pytest.mark.asyncio
    async def test_get_current_permission_context_new_context(
        self,
        mock_profile: Profile,
        mock_authorization_service: AsyncMock,
        mock_permission_context: UserPermissionContext,
    ):
        """Test get_current_permission_context creates new context."""
        # Arrange
        request = MagicMock(spec=Request)
        request.state = MagicMock()
        request.state.requester = CheckPermissionResult(can_action=True, user_id=1)
        
        # No existing permission_context
        request.state.permission_context = None

        # Act
        context = await get_current_permission_context(
            request=request,
            current_profile=mock_profile,
            service=mock_authorization_service,
        )

        # Assert
        assert context == mock_permission_context
        assert request.state.permission_context == mock_permission_context
        mock_authorization_service.get_user_context.assert_called_once_with(
            profile_id=42, user_id=1
        )

    @pytest.mark.asyncio
    async def test_get_current_permission_context_existing_context(
        self,
        mock_profile: Profile,
        mock_authorization_service: AsyncMock,
        mock_permission_context: UserPermissionContext,
    ):
        """Test get_current_permission_context reuses existing context."""
        # Arrange
        request = MagicMock(spec=Request)
        request.state = MagicMock()
        request.state.requester = CheckPermissionResult(can_action=True, user_id=1)
        
        # Existing permission_context with same profile_id
        request.state.permission_context = mock_permission_context

        # Act
        context = await get_current_permission_context(
            request=request,
            current_profile=mock_profile,
            service=mock_authorization_service,
        )

        # Assert
        assert context == mock_permission_context
        # Service should not be called since context already exists
        mock_authorization_service.get_user_context.assert_not_called()

    @pytest.mark.asyncio
    async def test_get_authorization_policies(
        self,
        mock_permission_context: UserPermissionContext,
    ):
        """Test get_authorization_policies creates policies correctly."""
        # Arrange
        request = MagicMock(spec=Request)
        request.state = MagicMock()

        # Act
        policies = await get_authorization_policies(
            request=request,
            context=mock_permission_context,
        )

        # Assert
        assert isinstance(policies, AuthorizationPolicies)
        assert policies.context == mock_permission_context
        assert request.state.policies == policies

    @pytest.mark.asyncio
    async def test_requires_permission_with_existing_context(
        self,
        mock_profile: Profile,
        mock_permission_context: UserPermissionContext,
        mock_uow: MagicMock,
    ):
        """Test requires_permission with existing permission context."""
        # Arrange
        request = MagicMock(spec=Request)
        request.state = MagicMock()
        request.state.permission_context = mock_permission_context

        permission_checker = requires_permission("collaborator.create")

        # Act - should not raise exception
        await permission_checker(
            request=request,
            uow=mock_uow,
            current_profile=mock_profile,
        )

        # Assert - no exception raised means permission was granted

    @pytest.mark.asyncio
    async def test_requires_permission_denied(
        self,
        mock_profile: Profile,
        mock_permission_context: UserPermissionContext,
        mock_uow: MagicMock,
    ):
        """Test requires_permission raises HTTPException when permission denied."""
        # Arrange
        request = MagicMock(spec=Request)
        request.state = MagicMock()
        request.state.permission_context = mock_permission_context

        permission_checker = requires_permission("nonexistent.permission")

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await permission_checker(
                request=request,
                uow=mock_uow,
                current_profile=mock_profile,
            )
        
        assert exc_info.value.status_code == 403
        assert "Forbidden: insufficient permissions" in str(exc_info.value.detail)

    @pytest.mark.asyncio
    async def test_requires_permission_strict_mode_enabled(
        self,
        mock_profile: Profile,
        mock_uow: MagicMock,
        mock_authorization_service: AsyncMock,
        mock_permission_context: UserPermissionContext,
    ):
        """Test requires_permission in strict mode (AUTHZ_POLICY_ENABLED=true)."""
        # Arrange
        request = MagicMock(spec=Request)
        request.state = MagicMock()
        request.state.requester = CheckPermissionResult(can_action=True, user_id=1)
        request.state.permission_context = None  # No existing context

        permission_checker = requires_permission("collaborator.create")

        # Mock environment variable
        with patch.dict(os.environ, {"AUTHZ_POLICY_ENABLED": "true"}):
            with patch("app.depends.authorization.build_authorization_service") as mock_build:
                mock_build.return_value = mock_authorization_service

                # Act
                await permission_checker(
                    request=request,
                    uow=mock_uow,
                    current_profile=mock_profile,
                )

                # Assert
                mock_build.assert_called_once_with(mock_uow)
                mock_authorization_service.get_user_context.assert_called_once_with(
                    profile_id=42, user_id=1
                )
                assert request.state.permission_context == mock_permission_context

    @pytest.mark.asyncio
    async def test_requires_permission_strict_mode_disabled(
        self,
        mock_profile: Profile,
        mock_uow: MagicMock,
    ):
        """Test requires_permission in non-strict mode (AUTHZ_POLICY_ENABLED=false)."""
        # Arrange
        request = MagicMock(spec=Request)
        request.state = MagicMock()
        request.state.permission_context = None  # No existing context

        permission_checker = requires_permission("any.permission")

        # Mock environment variable
        with patch.dict(os.environ, {"AUTHZ_POLICY_ENABLED": "false"}):
            # Act - should not raise exception in non-strict mode
            await permission_checker(
                request=request,
                uow=mock_uow,
                current_profile=mock_profile,
            )

            # Assert - no exception raised, permission check was bypassed

    def test_fastapi_integration(self, mock_permission_context: UserPermissionContext):
        """Test FastAPI integration with authorization dependencies."""
        # Arrange
        app = FastAPI()

        @app.get("/test")
        async def test_endpoint(
            policies: AuthorizationPolicies = Depends(get_authorization_policies),
        ):
            return {"can_create": policies.collaborator.can_create()}

        # Mock the dependencies
        def mock_get_policies():
            return AuthorizationPolicies(mock_permission_context)

        app.dependency_overrides[get_authorization_policies] = mock_get_policies

        client = TestClient(app)

        # Act
        response = client.get("/test")

        # Assert
        assert response.status_code == 200
        assert response.json() == {"can_create": True}

    def test_requires_permission_decorator_function_creation(self):
        """Test that requires_permission creates a proper dependency function."""
        # Arrange
        permission_code = "test.permission"
        
        # Act
        dependency_func = requires_permission(permission_code)
        
        # Assert
        assert callable(dependency_func)
        # The function should be async
        import inspect
        assert inspect.iscoroutinefunction(dependency_func)

    @pytest.mark.asyncio
    async def test_requires_permission_decorator_with_mock_context(
        self,
        mock_permission_context: UserPermissionContext,
        mock_profile: Profile,
        mock_uow: MagicMock,
    ):
        """Test requires_permission decorator with mocked context."""
        # Arrange
        request = MagicMock(spec=Request)
        request.state = MagicMock()
        request.state.permission_context = mock_permission_context

        permission_checker = requires_permission("collaborator.create")

        # Act - should not raise exception since mock_permission_context has this permission
        await permission_checker(
            request=request,
            uow=mock_uow,
            current_profile=mock_profile,
        )

        # Assert - no exception raised means test passed

    @pytest.mark.asyncio
    async def test_context_propagation_through_request_lifecycle(
        self,
        mock_profile: Profile,
        mock_authorization_service: AsyncMock,
        mock_permission_context: UserPermissionContext,
    ):
        """Test that permission context is properly propagated through request lifecycle."""
        # Arrange
        request = MagicMock(spec=Request)
        request.state = MagicMock()
        request.state.requester = CheckPermissionResult(can_action=True, user_id=1)
        request.state.permission_context = None

        # Act - simulate request lifecycle
        # 1. Get permission context
        context1 = await get_current_permission_context(
            request=request,
            current_profile=mock_profile,
            service=mock_authorization_service,
        )

        # 2. Get policies (should reuse context)
        policies = await get_authorization_policies(
            request=request,
            context=context1,
        )

        # 3. Get context again (should reuse existing)
        context2 = await get_current_permission_context(
            request=request,
            current_profile=mock_profile,
            service=mock_authorization_service,
        )

        # Assert
        assert context1 == context2 == mock_permission_context
        assert policies.context == mock_permission_context
        assert request.state.permission_context == mock_permission_context
        assert request.state.policies == policies
        
        # Service should only be called once
        mock_authorization_service.get_user_context.assert_called_once()

    @pytest.mark.asyncio
    async def test_error_handling_in_dependencies(
        self,
        mock_profile: Profile,
        mock_authorization_service: AsyncMock,
    ):
        """Test error handling in authorization dependencies."""
        # Arrange
        request = MagicMock(spec=Request)
        request.state = MagicMock()
        request.state.requester = CheckPermissionResult(can_action=True, user_id=1)
        request.state.permission_context = None

        # Mock service to raise exception
        mock_authorization_service.get_user_context.side_effect = Exception("Database error")

        # Act & Assert
        with pytest.raises(Exception, match="Database error"):
            await get_current_permission_context(
                request=request,
                current_profile=mock_profile,
                service=mock_authorization_service,
            )
