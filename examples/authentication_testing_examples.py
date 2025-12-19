"""
Ví dụ sử dụng Authentication Testing Framework

File này chứa các ví dụ cụ thể về cách sử dụng authentication testing framework
để test các scenarios khác nhau trong ứng dụng.
"""

import pytest
from tests.utils.auth_utils import (
    AuthenticatedTestClient,
    AuthHeadersBuilder,
    AuthTestAssertions,
    TestAuthUtils,
    UserContext,
)

# =============================================================================
# VÍ DỤ 1: BASIC AUTHENTICATION TESTING
# =============================================================================


class TestBasicAuthentication:
    """Ví dụ cơ bản về authentication testing"""

    async def test_create_authenticated_client_simple(self, client):
        """Ví dụ đơn giản tạo authenticated client"""
        # Tạo authenticated client với user "le"
        auth_client = TestAuthUtils.create_authenticated_client(client, "le")

        # Sử dụng như AsyncClient bình thường
        response = await auth_client.get("/api/user/profile")

        # Verify response
        assert response.status_code == 200
        assert "user_id" in response.json()

    async def test_manual_user_context_creation(self, client):
        """Ví dụ tạo UserContext thủ công"""
        # Tạo user context với thông tin cụ thể
        user_context = UserContext(
            user_id=1,
            profile_id=1,
            full_name="TRỊNH THỊ LỆ",
            token="le_user_token",
            service_id="collaborator-service",
        )

        # Tạo authenticated client
        auth_client = AuthenticatedTestClient(client, user_context)

        # Test API call
        response = await auth_client.get("/api/user/info")
        assert response.status_code == 200

    async def test_headers_builder_pattern(self, client):
        """Ví dụ sử dụng AuthHeadersBuilder"""
        # Lấy user context
        user_context = TestAuthUtils.get_user_context("le")

        # Tạo headers với builder pattern
        headers = (
            AuthHeadersBuilder()
            .with_user(user_context)
            .with_service_id("custom-service-id")
            .build()
        )

        # Sử dụng headers trực tiếp
        response = await client.get("/api/protected-endpoint", headers=headers)
        assert response.status_code == 200


# =============================================================================
# VÍ DỤ 2: TESTING DIFFERENT USER PERMISSIONS
# =============================================================================


class TestUserPermissions:
    """Ví dụ test các quyền user khác nhau"""

    @pytest.mark.parametrize(
        "user_name,expected_status",
        [
            ("le", 200),  # User có quyền
            ("admin", 200),  # Admin có quyền
            ("regular_user", 403),  # User thường không có quyền
        ],
    )
    async def test_endpoint_permissions(self, client, user_name, expected_status):
        """Test permissions với nhiều users khác nhau"""
        auth_client = TestAuthUtils.create_authenticated_client(client, user_name)

        response = await auth_client.get("/api/admin/sensitive-data")
        assert response.status_code == expected_status

    async def test_user_with_permission_success(self, client):
        """Test user có quyền truy cập thành công"""
        auth_client = TestAuthUtils.create_authenticated_client(client, "le")

        response = await auth_client.post(
            "/collaborator/import2?start_row=1&end_row=10"
        )

        # Sử dụng assertion helper
        AuthTestAssertions.assert_success(response)
        assert response.status_code == 202
        assert "task_id" in response.json()

    async def test_user_without_permission_forbidden(self, client):
        """Test user không có quyền nhận 403"""
        auth_client = TestAuthUtils.create_authenticated_client(
            client, "user_no_permission"
        )

        response = await auth_client.post("/admin/delete-all-data")

        # Sử dụng assertion helper
        AuthTestAssertions.assert_forbidden(response)
        assert response.json()["code"] == "FORBIDDEN"


# =============================================================================
# VÍ DỤ 3: TESTING AUTHENTICATION ERRORS
# =============================================================================


class TestAuthenticationErrors:
    """Ví dụ test các lỗi authentication"""

    async def test_invalid_token_unauthorized(self, client):
        """Test token không hợp lệ nhận 401"""
        # Tạo user với token không hợp lệ
        invalid_user = UserContext(
            user_id=999,
            profile_id=999,
            full_name="Invalid User",
            token="invalid_token_12345",
            service_id="test-service",
        )

        auth_client = AuthenticatedTestClient(client, invalid_user)
        response = await auth_client.get("/api/protected")

        # Assert 401 Unauthorized
        AuthTestAssertions.assert_unauthorized(response)
        assert response.json()["code"] == "UNAUTHORIZED"

    async def test_expired_token_unauthorized(self, client):
        """Test token hết hạn nhận 401"""
        # Tạo user với token đã hết hạn
        expired_user = UserContext(
            user_id=1,
            profile_id=1,
            full_name="Expired User",
            token="expired_token",
            service_id="collaborator-service",
        )

        auth_client = AuthenticatedTestClient(client, expired_user)
        response = await auth_client.get("/api/user/profile")

        AuthTestAssertions.assert_unauthorized(response)

    async def test_missing_headers_bad_request(self, client):
        """Test thiếu headers cần thiết"""
        # Gọi API mà không có authentication headers
        response = await client.get("/api/protected-endpoint")

        # Có thể nhận 400 hoặc 401 tùy thuộc vào implementation
        assert response.status_code in [400, 401]


# =============================================================================
# VÍ DỤ 4: FILE UPLOAD WITH AUTHENTICATION
# =============================================================================


class TestFileUploadAuthentication:
    """Ví dụ test file upload với authentication"""

    async def test_file_upload_with_auth_success(self, client):
        """Test upload file thành công với authentication"""
        auth_client = TestAuthUtils.create_authenticated_client(client, "le")

        # Chuẩn bị test file
        test_file_content = (
            b"name,email\nJohn Doe,john@example.com\nJane Smith,jane@example.com"
        )

        response = await auth_client.post(
            "/collaborator/import2?start_row=1&end_row=10",
            files={
                "file": (
                    "test_collaborators.xlsx",
                    test_file_content,
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            },
        )

        assert response.status_code == 202
        response_data = response.json()
        assert "task_id" in response_data
        assert response_data["message"] == "Import task started"

    async def test_file_upload_without_permission(self, client):
        """Test upload file không có quyền"""
        auth_client = TestAuthUtils.create_authenticated_client(client, "regular_user")

        test_file_content = b"test,data\n1,value"

        response = await auth_client.post(
            "/collaborator/import2",
            files={
                "file": (
                    "test.xlsx",
                    test_file_content,
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            },
        )

        AuthTestAssertions.assert_forbidden(response)

    async def test_file_upload_with_custom_headers(self, client):
        """Test upload file với custom headers"""
        user_context = TestAuthUtils.get_user_context("le")

        # Tạo headers với additional custom headers
        headers = AuthHeadersBuilder().with_user(user_context).build()

        # Thêm custom headers
        headers["X-Request-ID"] = "test-request-123"
        headers["X-Client-Version"] = "1.0.0"

        test_file_content = b"test,data\n1,value"

        response = await client.post(
            "/collaborator/import2?start_row=1&end_row=5",
            headers=headers,
            files={
                "file": (
                    "test.xlsx",
                    test_file_content,
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            },
        )

        assert response.status_code == 202


# =============================================================================
# VÍ DỤ 5: ADVANCED TESTING SCENARIOS
# =============================================================================


class TestAdvancedScenarios:
    """Ví dụ các scenarios testing nâng cao"""

    async def test_multiple_users_same_endpoint(self, client):
        """Test cùng một endpoint với nhiều users khác nhau"""
        # Tạo clients cho các users khác nhau
        le_client = TestAuthUtils.create_authenticated_client(client, "le")
        admin_client = TestAuthUtils.create_authenticated_client(client, "admin")
        user_client = TestAuthUtils.create_authenticated_client(client, "regular_user")

        # Test với user có quyền
        response = await le_client.get("/api/collaborator/list")
        assert response.status_code == 200

        # Test với admin
        response = await admin_client.get("/api/collaborator/list")
        assert response.status_code == 200

        # Test với user không có quyền
        response = await user_client.get("/api/collaborator/list")
        AuthTestAssertions.assert_forbidden(response)

    async def test_service_to_service_authentication(self, client):
        """Test authentication giữa các services"""
        # Tạo user context cho service-to-service call
        service_user = UserContext(
            user_id=0,  # Service user thường có user_id = 0
            profile_id=0,
            full_name="Service Account",
            token="service_token",
            service_id="internal-service",
        )

        auth_client = AuthenticatedTestClient(client, service_user)

        response = await auth_client.post(
            "/api/internal/sync-data",
            json={"source": "external-system", "data": {"key": "value"}},
        )

        assert response.status_code == 200

    async def test_token_refresh_scenario(self, client):
        """Test scenario refresh token"""
        # Tạo user với token sắp hết hạn
        user_context = TestAuthUtils.get_user_context("le")
        auth_client = AuthenticatedTestClient(client, user_context)

        # Gọi API để refresh token
        response = await auth_client.post("/auth/refresh-token")
        assert response.status_code == 200

        # Verify token mới
        new_token = response.json()["access_token"]
        assert new_token != user_context.token

    async def test_concurrent_requests_same_user(self, client):
        """Test multiple requests đồng thời với cùng user"""
        import asyncio

        auth_client = TestAuthUtils.create_authenticated_client(client, "le")

        # Tạo multiple requests đồng thời
        tasks = [auth_client.get(f"/api/data/{i}") for i in range(5)]

        responses = await asyncio.gather(*tasks)

        # Verify tất cả requests thành công
        for response in responses:
            assert response.status_code == 200


# =============================================================================
# VÍ DỤ 6: PYTEST FIXTURES USAGE
# =============================================================================


@pytest.fixture
async def auth_clients(client):
    """Fixture cung cấp multiple authenticated clients"""
    return {
        "le": TestAuthUtils.create_authenticated_client(client, "le"),
        "admin": TestAuthUtils.create_authenticated_client(client, "admin"),
        "user": TestAuthUtils.create_authenticated_client(client, "regular_user"),
        "manager": TestAuthUtils.create_authenticated_client(client, "manager"),
    }


@pytest.fixture
async def le_client(client):
    """Fixture cho user LE"""
    return TestAuthUtils.create_authenticated_client(client, "le")


@pytest.fixture
async def admin_client(client):
    """Fixture cho admin user"""
    return TestAuthUtils.create_authenticated_client(client, "admin")


class TestWithFixtures:
    """Ví dụ sử dụng fixtures"""

    async def test_with_specific_user_fixture(self, le_client):
        """Test sử dụng fixture cho user cụ thể"""
        response = await le_client.get("/api/user/dashboard")
        assert response.status_code == 200

    async def test_with_multiple_clients_fixture(self, auth_clients):
        """Test sử dụng fixture với multiple clients"""
        # Test admin endpoint
        response = await auth_clients["admin"].get("/api/admin/stats")
        assert response.status_code == 200

        # Test user endpoint
        response = await auth_clients["user"].get("/api/admin/stats")
        AuthTestAssertions.assert_forbidden(response)

    async def test_compare_user_responses(self, auth_clients):
        """Test so sánh responses từ các users khác nhau"""
        # Lấy data từ admin
        admin_response = await auth_clients["admin"].get("/api/users/list")
        admin_data = admin_response.json()

        # Lấy data từ manager
        manager_response = await auth_clients["manager"].get("/api/users/list")
        manager_data = manager_response.json()

        # Admin thấy nhiều data hơn manager
        assert len(admin_data["users"]) >= len(manager_data["users"])


# =============================================================================
# VÍ DỤ 7: ERROR HANDLING AND DEBUGGING
# =============================================================================


class TestErrorHandlingExamples:
    """Ví dụ xử lý lỗi và debugging"""

    async def test_debug_authentication_headers(self, client):
        """Ví dụ debug authentication headers"""
        user_context = TestAuthUtils.get_user_context("le")

        # In ra headers để debug
        headers = user_context.get_auth_headers()
        print(f"Authentication headers: {headers}")

        # Verify từng header
        assert "service-management-id" in headers
        assert "user-token" in headers
        assert "Authorization" in headers
        assert headers["Authorization"].startswith("Bearer ")

    async def test_handle_authentication_failure(self, client):
        """Ví dụ xử lý authentication failure"""
        try:
            # Tạo user với thông tin không hợp lệ
            invalid_user = UserContext(
                user_id=-1,
                profile_id=-1,
                full_name="Invalid User",
                token="",
                service_id="",
            )

            auth_client = AuthenticatedTestClient(client, invalid_user)
            response = await auth_client.get("/api/protected")

            # Xử lý response lỗi
            if response.status_code == 401:
                error_data = response.json()
                print(f"Authentication failed: {error_data['message']}")
                assert error_data["code"] == "UNAUTHORIZED"

        except Exception as e:
            print(f"Exception during authentication test: {e}")
            # Log error for debugging
            import logging

            logging.error(f"Authentication test failed: {e}")

    async def test_verify_user_permissions_debug(self, client):
        """Ví dụ debug user permissions"""
        # Lấy thông tin user
        user_context = TestAuthUtils.get_user_context("le")
        print(f"Testing with user: {user_context.full_name}")
        print(f"User ID: {user_context.user_id}")
        print(f"Profile ID: {user_context.profile_id}")

        auth_client = AuthenticatedTestClient(client, user_context)

        # Test endpoint và log kết quả
        response = await auth_client.get("/api/user/permissions")

        if response.status_code == 200:
            permissions = response.json()["permissions"]
            print(f"User permissions: {permissions}")
            assert len(permissions) > 0
        else:
            print(f"Failed to get permissions: {response.status_code}")
            print(f"Response: {response.json()}")


# =============================================================================
# VÍ DỤ 8: PERFORMANCE TESTING
# =============================================================================


class TestPerformanceExamples:
    """Ví dụ performance testing với authentication"""

    async def test_authentication_performance(self, client):
        """Test performance của authentication"""
        import time

        # Measure time để tạo authenticated client
        start_time = time.time()
        auth_client = TestAuthUtils.create_authenticated_client(client, "le")
        creation_time = time.time() - start_time

        print(f"Client creation time: {creation_time:.4f} seconds")
        assert creation_time < 0.1  # Should be fast

        # Measure time cho API call
        start_time = time.time()
        response = await auth_client.get("/api/fast-endpoint")
        request_time = time.time() - start_time

        print(f"Request time: {request_time:.4f} seconds")
        assert response.status_code == 200
        assert request_time < 1.0  # Should complete within 1 second

    async def test_multiple_clients_memory_usage(self, client):
        """Test memory usage với multiple clients"""
        import os

        import psutil

        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss

        # Tạo nhiều authenticated clients
        clients = []
        for i in range(10):
            auth_client = TestAuthUtils.create_authenticated_client(client, "le")
            clients.append(auth_client)

        final_memory = process.memory_info().rss
        memory_increase = final_memory - initial_memory

        print(f"Memory increase: {memory_increase / 1024 / 1024:.2f} MB")

        # Memory increase should be reasonable
        assert memory_increase < 50 * 1024 * 1024  # Less than 50MB


if __name__ == "__main__":
    """
    Chạy file này để xem các ví dụ hoạt động:
    
    python examples/authentication_testing_examples.py
    
    Hoặc chạy specific test:
    
    pytest examples/authentication_testing_examples.py::TestBasicAuthentication::test_create_authenticated_client_simple -v
    """
    print("Authentication Testing Framework Examples")
    print("========================================")
    print("Các ví dụ trong file này bao gồm:")
    print("1. Basic Authentication Testing")
    print("2. Testing Different User Permissions")
    print("3. Testing Authentication Errors")
    print("4. File Upload with Authentication")
    print("5. Advanced Testing Scenarios")
    print("6. Pytest Fixtures Usage")
    print("7. Error Handling and Debugging")
    print("8. Performance Testing")
    print("\nSử dụng pytest để chạy các test examples.")
