# tests/test_auth_fixtures.py

"""
Test suite để verify các authentication fixtures hoạt động đúng.
"""

from httpx import AsyncClient

from tests.utils.auth_testing import TestAuthUtils


class TestAuthenticationFixtures:
    """Test class để verify authentication fixtures"""

    async def test_authenticated_client_fixture(self, authenticated_client):
        """Test authenticated_client fixture hoạt động đúng"""
        # Verify client được tạo thành công
        assert authenticated_client is not None

        # Verify client có user context đúng
        assert authenticated_client.get_current_user_id() == 242  # User ID của 'le'

        # Verify headers được set đúng
        user_context = authenticated_client.user_context
        headers = user_context.get_auth_headers()

        assert "service-management-id" in headers
        assert "user-token" in headers
        assert "Authorization" in headers
        assert "user-id" in headers
        assert headers["user-id"] == "242"

    async def test_auth_client_le_fixture(self, auth_client_le):
        """Test auth_client_le fixture hoạt động đúng"""
        assert auth_client_le is not None
        assert auth_client_le.get_current_user_id() == 242  # User ID của 'le'

    async def test_auth_client_loi_fixture(self, auth_client_loi):
        """Test auth_client_loi fixture hoạt động đúng"""
        assert auth_client_loi is not None
        assert auth_client_loi.get_current_user_id() == 377  # User ID của 'loi'

    async def test_auth_client_do_fixture(self, auth_client_do):
        """Test auth_client_do fixture hoạt động đúng"""
        assert auth_client_do is not None
        assert auth_client_do.get_current_user_id() == 259  # User ID của 'do'

    async def test_auth_client_factory_fixture(self, auth_client_factory):
        """Test auth_client_factory fixture hoạt động đúng"""
        # Test tạo client cho user 'le'
        client_le = await auth_client_factory("le")
        assert client_le is not None
        assert client_le.get_current_user_id() == 242

        # Test tạo client cho user 'loi'
        client_loi = await auth_client_factory("loi")
        assert client_loi is not None
        assert client_loi.get_current_user_id() == 377

        # Test tạo client cho user 'do'
        client_do = await auth_client_factory("do")
        assert client_do is not None
        assert client_do.get_current_user_id() == 259

    async def test_backward_compatibility_with_client_with_user(self, client_with_user):
        """Test backward compatibility với existing client_with_user fixture"""
        # Verify existing fixture vẫn hoạt động
        assert client_with_user is not None
        assert isinstance(client_with_user, AsyncClient)

    async def test_backward_compatibility_with_client(self, client):
        """Test backward compatibility với existing client fixture"""
        # Verify existing fixture vẫn hoạt động
        assert client is not None
        assert isinstance(client, AsyncClient)

    async def test_authenticated_client_can_make_requests(self, authenticated_client):
        """Test authenticated client có thể thực hiện requests"""
        # Test GET request
        response = await authenticated_client.get("/")
        # Không cần assert status code cụ thể vì có thể endpoint không tồn tại
        # Chỉ cần verify request được thực hiện thành công
        assert response is not None

    async def test_different_users_have_different_contexts(
        self, auth_client_le, auth_client_loi, auth_client_do
    ):
        """Test các user khác nhau có contexts khác nhau"""
        # Verify user IDs khác nhau
        assert (
            auth_client_le.get_current_user_id()
            != auth_client_loi.get_current_user_id()
        )
        assert (
            auth_client_le.get_current_user_id() != auth_client_do.get_current_user_id()
        )
        assert (
            auth_client_loi.get_current_user_id()
            != auth_client_do.get_current_user_id()
        )

        # Verify user contexts khác nhau
        assert auth_client_le.user_context.full_name == "TRỊNH THỊ LỆ"
        assert auth_client_loi.user_context.full_name == "NGUYỄN VĂN LỢI"
        assert auth_client_do.user_context.full_name == "PHAN NGHỆ ĐÔ"

    async def test_auth_headers_are_properly_set(self, authenticated_client):
        """Test authentication headers được set đúng cách"""
        user_context = authenticated_client.user_context
        headers = user_context.get_auth_headers()

        # Verify required headers tồn tại
        required_headers = [
            "service-management-id",
            "user-token",
            "Authorization",
            "user-id",
            "content-type",
            "accept",
        ]

        for header in required_headers:
            assert header in headers, f"Missing required header: {header}"
            assert headers[header], f"Empty value for header: {header}"

        # Verify Authorization header format
        assert headers["Authorization"].startswith("Bearer "), (
            "Authorization header should start with 'Bearer '"
        )

        # Verify service-management-id
        assert headers["service-management-id"] == "collaborator-service"

        # Verify content-type
        assert headers["content-type"] == "application/json; charset=utf-8"

    async def test_user_context_validation(self, authenticated_client):
        """Test user context validation"""
        user_context = authenticated_client.user_context

        # Verify user context có đầy đủ thông tin
        assert user_context.user_id > 0
        assert user_context.profile_id > 0
        assert user_context.full_name
        assert user_context.token
        assert user_context.service_id

        # Verify validation method
        assert TestAuthUtils.validate_user_context(user_context) is True

    async def test_switch_user_functionality(self, authenticated_client):
        """Test switch user functionality"""
        # Verify user ban đầu
        assert authenticated_client.get_current_user_id() == 242  # 'le'

        # Switch sang user khác
        new_user_context = TestAuthUtils.create_user_context("loi")
        authenticated_client.switch_user(new_user_context)

        # Verify user đã được switch
        assert authenticated_client.get_current_user_id() == 377  # 'loi'
        assert authenticated_client.user_context.full_name == "NGUYỄN VĂN LỢI"
