# tests/test_auth_integration_demo.py

"""
Demo integration test cho Authentication Testing Framework

Minh họa cách sử dụng authentication framework với API endpoints thực tế.
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from tests.utils.auth_testing import TestAuthUtils


@pytest.mark.asyncio
class TestAuthenticationIntegration:
    """Demo integration tests sử dụng authentication framework"""

    async def test_authenticated_client_with_le_user(
        self, client: AsyncClient, db_session: AsyncSession
    ):
        """Demo test sử dụng AuthenticatedTestClient với user LE"""
        # Tạo authenticated client cho user LE (TRỊNH THỊ LỆ)
        auth_client = TestAuthUtils.create_authenticated_client(client, "le")

        # Verify user context
        assert auth_client.get_current_user_id() == 242  # UserIdEnum.LE

        # Test có thể gọi API với authentication headers
        # Ví dụ: gọi một endpoint đơn giản (nếu có)
        # response = await auth_client.get("/some-endpoint")
        # assert response.status_code == 200

        # Demo switch user
        auth_client.switch_user(TestAuthUtils.create_user_context("loi"))
        assert auth_client.get_current_user_id() == 377  # UserIdEnum.LOI

    async def test_manual_headers_creation(self, client: AsyncClient):
        """Demo tạo headers thủ công cho test cases đặc biệt"""
        # Tạo headers cho user LE
        headers = TestAuthUtils.create_headers_for_user("le")

        # Verify headers có đầy đủ thông tin cần thiết
        assert "service-management-id" in headers
        assert "user-token" in headers
        assert "Authorization" in headers
        assert "user-id" in headers
        assert headers["user-id"] == "242"

        # Có thể sử dụng headers này với client thông thường
        # response = await client.get("/some-endpoint", headers=headers)

    async def test_custom_headers_builder(self, client: AsyncClient):
        """Demo sử dụng AuthHeadersBuilder cho custom scenarios"""
        # Tạo user context
        user_context = TestAuthUtils.create_user_context("le")

        # Build custom headers với override
        headers = (
            TestAuthUtils.build_custom_headers()
            .with_user(user_context)
            .with_service_id("custom-service")
            .with_custom_header("X-Test-Mode", "integration")
            .build()
        )

        # Verify custom headers
        assert headers["service-management-id"] == "custom-service"  # Override
        assert headers["X-Test-Mode"] == "integration"  # Custom header
        assert headers["user-id"] == "242"  # Từ user context

        # Có thể sử dụng với client
        # response = await client.get("/some-endpoint", headers=headers)

    def test_available_users(self):
        """Demo kiểm tra các users có sẵn"""
        from app.utils.test_util import get_available_test_users

        available_users = get_available_test_users()

        # Verify có đủ test users
        expected_users = ["le", "loi", "do", "minhtrung", "toan"]
        for user in expected_users:
            assert user in available_users

        # Có thể tạo context cho tất cả users
        for user in available_users:
            user_context = TestAuthUtils.create_user_context(user)
            assert user_context.user_id > 0
            assert user_context.full_name is not None
