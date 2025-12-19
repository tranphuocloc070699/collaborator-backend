# tests/test_auth_framework.py

"""
Tests cho Authentication Testing Framework

Kiểm tra các components của authentication testing framework hoạt động đúng.
"""

import pytest
from httpx import AsyncClient

from tests.utils.auth_testing import (
    AuthenticatedTestClient,
    AuthHeadersBuilder,
    TestAuthUtils,
    UserContext,
)


class TestUserContext:
    """Test UserContext dataclass"""

    def test_create_user_context(self):
        """Test tạo UserContext với thông tin cơ bản"""
        user_context = UserContext(
            user_id=242, profile_id=50, full_name="TRỊNH THỊ LỆ", token="test_token"
        )

        assert user_context.user_id == 242
        assert user_context.profile_id == 50
        assert user_context.full_name == "TRỊNH THỊ LỆ"
        assert user_context.token == "test_token"
        assert user_context.service_id == "collaborator-service"  # Default value

    def test_get_auth_headers(self):
        """Test tạo authentication headers từ UserContext"""
        user_context = UserContext(
            user_id=242, profile_id=50, full_name="TRỊNH THỊ LỆ", token="test_token"
        )

        headers = user_context.get_auth_headers()

        # Kiểm tra các headers cần thiết có mặt
        assert "service-management-id" in headers
        assert "user-token" in headers
        assert "Authorization" in headers
        assert "user-id" in headers
        assert "content-type" in headers
        assert "accept" in headers

        # Kiểm tra giá trị
        assert headers["service-management-id"] == "collaborator-service"
        assert headers["user-token"] == "test_token"
        assert headers["user-id"] == "242"
        assert headers["Authorization"].startswith("Bearer ")
        assert headers["content-type"] == "application/json; charset=utf-8"
        assert headers["accept"] == "application/json"


class TestAuthHeadersBuilder:
    """Test AuthHeadersBuilder class"""

    def test_builder_pattern(self):
        """Test builder pattern hoạt động đúng"""
        user_context = UserContext(
            user_id=242, profile_id=50, full_name="TRỊNH THỊ LỆ", token="test_token"
        )

        builder = AuthHeadersBuilder()
        headers = (
            builder.with_user(user_context)
            .with_service_id("custom-service")
            .with_custom_header("X-Custom", "custom-value")
            .build()
        )

        # Kiểm tra headers được build đúng
        assert headers["service-management-id"] == "custom-service"  # Override
        assert headers["user-token"] == "test_token"  # Từ user context
        assert headers["X-Custom"] == "custom-value"  # Custom header
        assert headers["user-id"] == "242"

    def test_empty_builder(self):
        """Test builder rỗng"""
        builder = AuthHeadersBuilder()
        headers = builder.build()

        assert headers == {}

    def test_override_methods(self):
        """Test các override methods"""
        builder = AuthHeadersBuilder()
        headers = (
            builder.with_service_id("test-service")
            .with_user_token("custom-token")
            .with_authorization("custom-auth-token")
            .build()
        )

        assert headers["service-management-id"] == "test-service"
        assert headers["user-token"] == "custom-token"
        assert headers["Authorization"] == "Bearer custom-auth-token"


class TestTestAuthUtils:
    """Test TestAuthUtils utility functions"""

    def test_create_user_context_valid_user(self):
        """Test tạo UserContext cho user hợp lệ"""
        user_context = TestAuthUtils.create_user_context("le")

        assert user_context.user_id == 242  # UserIdEnum.LE
        assert user_context.profile_id == 50  # ProfileIdEnum.LE
        assert user_context.full_name == "TRỊNH THỊ LỆ"
        assert user_context.token is not None
        assert user_context.service_id == "collaborator-service"

    def test_create_user_context_invalid_user(self):
        """Test tạo UserContext cho user không tồn tại"""
        with pytest.raises(KeyError) as exc_info:
            TestAuthUtils.create_user_context("invalid_user")

        assert "không tồn tại" in str(exc_info.value)
        assert "Available users:" in str(exc_info.value)

    def test_create_headers_for_user(self):
        """Test tạo headers cho user"""
        headers = TestAuthUtils.create_headers_for_user("le")

        # Kiểm tra các headers cần thiết
        assert "service-management-id" in headers
        assert "user-token" in headers
        assert "Authorization" in headers
        assert "user-id" in headers
        assert headers["user-id"] == "242"  # UserIdEnum.LE

    def test_build_custom_headers(self):
        """Test tạo custom headers builder"""
        builder = TestAuthUtils.build_custom_headers()

        assert isinstance(builder, AuthHeadersBuilder)

        # Test có thể sử dụng builder
        headers = builder.with_service_id("test").build()
        assert headers["service-management-id"] == "test"


@pytest.mark.asyncio
class TestAuthenticatedTestClient:
    """Test AuthenticatedTestClient class"""

    async def test_client_initialization(self, client: AsyncClient):
        """Test khởi tạo AuthenticatedTestClient"""
        user_context = TestAuthUtils.create_user_context("le")
        auth_client = AuthenticatedTestClient(client, user_context)

        assert auth_client.client == client
        assert auth_client.user_context == user_context
        assert auth_client.get_current_user_id() == 242

    async def test_switch_user(self, client: AsyncClient):
        """Test switch user functionality"""
        user_context_le = TestAuthUtils.create_user_context("le")
        user_context_loi = TestAuthUtils.create_user_context("loi")

        auth_client = AuthenticatedTestClient(client, user_context_le)
        assert auth_client.get_current_user_id() == 242  # LE

        auth_client.switch_user(user_context_loi)
        assert auth_client.get_current_user_id() == 377  # LOI

    async def test_create_authenticated_client(self, client: AsyncClient):
        """Test utility function tạo authenticated client"""
        auth_client = TestAuthUtils.create_authenticated_client(client, "le")

        assert isinstance(auth_client, AuthenticatedTestClient)
        assert auth_client.get_current_user_id() == 242
