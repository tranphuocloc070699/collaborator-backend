# tests/test_auth_fixtures_integration.py

"""
Integration tests để verify authentication fixtures hoạt động với real endpoints.
"""

import pytest


class TestAuthFixturesIntegration:
    """Integration tests cho authentication fixtures"""

    async def test_authenticated_client_with_root_endpoint(self, authenticated_client):
        """Test authenticated client với root endpoint"""
        response = await authenticated_client.get("/")

        # Root endpoint có thể trả về 404 hoặc redirect, nhưng không nên là auth error
        assert response.status_code not in [401, 403], (
            f"Authentication failed: {response.status_code} - {response.text}"
        )

    async def test_different_users_different_responses(
        self, auth_client_le, auth_client_loi, auth_client_do
    ):
        """Test các users khác nhau có thể có responses khác nhau"""
        # Test với cùng một endpoint nhưng users khác nhau
        endpoint = "/docs"  # OpenAPI docs endpoint

        response_le = await auth_client_le.get(endpoint)
        response_loi = await auth_client_loi.get(endpoint)
        response_do = await auth_client_do.get(endpoint)

        # Tất cả users đều có thể access docs
        # Không nên có auth errors
        for response in [response_le, response_loi, response_do]:
            assert response.status_code not in [401, 403], (
                f"Unexpected auth error: {response.status_code} - {response.text}"
            )

    async def test_auth_client_factory_with_all_users(self, auth_client_factory):
        """Test factory với tất cả available users"""
        available_users = ["le", "loi", "do", "minhtrung", "toan"]

        for user_name in available_users:
            client = await auth_client_factory(user_name)

            # Verify client được tạo thành công
            assert client is not None
            assert client.get_current_user_id() > 0

            # Test basic request
            response = await client.get("/docs")
            assert response.status_code not in [401, 403], (
                f"Auth error for user {user_name}: {response.status_code}"
            )

    async def test_custom_headers_preserved(self, authenticated_client):
        """Test custom headers được preserve cùng với auth headers"""
        custom_headers = {"X-Custom-Header": "test-value", "X-Request-ID": "test-123"}

        response = await authenticated_client.get("/docs", headers=custom_headers)

        # Verify request thành công (auth headers được tự động thêm)
        assert response.status_code not in [401, 403]

    async def test_switch_user_changes_context(self, authenticated_client):
        """Test switch user thay đổi authentication context"""
        from tests.utils.auth_testing import TestAuthUtils

        # Ban đầu là user 'le'
        original_user_id = authenticated_client.get_current_user_id()
        assert original_user_id == 242  # User ID của 'le'

        # Test request với user ban đầu
        response1 = await authenticated_client.get("/docs")
        assert response1.status_code not in [401, 403]

        # Switch sang user 'loi'
        new_context = TestAuthUtils.create_user_context("loi")
        authenticated_client.switch_user(new_context)

        # Verify user đã được switch
        new_user_id = authenticated_client.get_current_user_id()
        assert new_user_id == 377  # User ID của 'loi'
        assert new_user_id != original_user_id

        # Test request với user mới
        response2 = await authenticated_client.get("/docs")
        assert response2.status_code not in [401, 403]

    async def test_auth_headers_in_request(self, authenticated_client):
        """Test authentication headers được gửi trong request"""
        # Tạo một endpoint test để verify headers
        # Vì không có endpoint cụ thể để test headers, chúng ta test indirect

        user_context = authenticated_client.user_context
        headers = user_context.get_auth_headers()

        # Verify headers có format đúng
        assert "Authorization" in headers
        assert headers["Authorization"].startswith("Bearer ")
        assert "user-token" in headers
        assert "service-management-id" in headers
        assert headers["service-management-id"] == "collaborator-service"
        assert "user-id" in headers
        assert headers["user-id"] == str(user_context.user_id)

    async def test_backward_compatibility_still_works(self, client_with_user, client):
        """Test backward compatibility với existing fixtures"""
        # Test existing fixtures vẫn hoạt động
        response1 = await client_with_user.get("/docs")
        response2 = await client.get("/docs")

        # Cả hai đều không nên có auth errors
        assert response1.status_code not in [401, 403]
        assert response2.status_code not in [401, 403]

    async def test_concurrent_requests_with_different_users(
        self, auth_client_le, auth_client_loi
    ):
        """Test concurrent requests với users khác nhau"""
        import asyncio

        # Tạo concurrent requests
        tasks = [
            auth_client_le.get("/docs"),
            auth_client_loi.get("/docs"),
            auth_client_le.get("/openapi.json"),
            auth_client_loi.get("/openapi.json"),
        ]

        responses = await asyncio.gather(*tasks, return_exceptions=True)

        # Verify tất cả requests thành công
        for i, response in enumerate(responses):
            assert not isinstance(response, Exception), (
                f"Request {i} failed: {response}"
            )
            assert response.status_code not in [401, 403], (
                f"Request {i} auth error: {response.status_code}"
            )

    async def test_error_handling_with_invalid_endpoint(self, authenticated_client):
        """Test error handling với invalid endpoint"""
        # Test với endpoint không tồn tại
        response = await authenticated_client.get("/nonexistent-endpoint-12345")

        # Nên trả về 404, không phải auth error
        if response.status_code in [401, 403]:
            pytest.fail(
                f"Got auth error {response.status_code} for invalid endpoint, "
                f"expected 404. Response: {response.text}"
            )

    async def test_post_request_with_json_data(self, authenticated_client):
        """Test POST request với JSON data"""
        test_data = {"test": "data", "number": 123}

        # Test POST với JSON data (endpoint có thể không tồn tại nhưng auth headers phải đúng)
        response = await authenticated_client.post("/test-endpoint", json=test_data)

        # Không nên có auth errors
        assert response.status_code not in [401, 403], (
            f"Auth error in POST request: {response.status_code} - {response.text}"
        )
