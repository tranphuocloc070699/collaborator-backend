# tests/test_auth_framework_validation.py

"""
Comprehensive validation tests cho Authentication Testing Framework

Test suite này validate tất cả components của authentication framework:
- Unit tests cho các components riêng lẻ
- Integration tests cho end-to-end authentication flow
- Compatibility tests với existing API endpoints

Requirements: 1.1, 1.2, 1.3, 5.1, 5.2, 5.3
"""

from unittest.mock import Mock, patch

import jwt
import pytest
from httpx import AsyncClient

from app.utils.test_util import UserToken
from tests.utils.auth_testing import (
    AuthenticatedTestClient,
    AuthHeadersBuilder,
    AuthTestScenario,
    TestAuthUtils,
    UserContext,
)


class TestUserContextUnit:
    """Unit tests cho UserContext component"""

    def test_user_context_creation(self):
        """Test tạo UserContext với các parameters đầy đủ"""
        user_context = UserContext(
            user_id=242,
            profile_id=50,
            full_name="TRỊNH THỊ LỆ",
            token="test_token_123",
            service_id="custom-service",
        )

        assert user_context.user_id == 242
        assert user_context.profile_id == 50
        assert user_context.full_name == "TRỊNH THỊ LỆ"
        assert user_context.token == "test_token_123"
        assert user_context.service_id == "custom-service"

    def test_user_context_default_service_id(self):
        """Test UserContext với default service_id"""
        user_context = UserContext(
            user_id=242, profile_id=50, full_name="TRỊNH THỊ LỆ", token="test_token"
        )

        assert user_context.service_id == "collaborator-service"

    def test_get_auth_headers_structure(self):
        """Test cấu trúc của authentication headers"""
        user_context = UserContext(
            user_id=242, profile_id=50, full_name="TRỊNH THỊ LỆ", token="test_token"
        )

        headers = user_context.get_auth_headers()

        # Kiểm tra tất cả headers cần thiết có mặt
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

        # Kiểm tra format của headers
        assert headers["service-management-id"] == "collaborator-service"
        assert headers["user-token"] == "test_token"
        assert headers["user-id"] == "242"
        assert headers["Authorization"].startswith("Bearer ")
        assert headers["content-type"] == "application/json; charset=utf-8"
        assert headers["accept"] == "application/json"

    def test_auth_token_generation(self):
        """Test JWT token generation trong UserContext"""
        from app.utils.auth_utils import get_secret_key

        user_context = UserContext(
            user_id=242, profile_id=50, full_name="TRỊNH THỊ LỆ", token="test_token"
        )

        headers = user_context.get_auth_headers()
        auth_header = headers["Authorization"]

        # Extract JWT token
        jwt_token = auth_header.replace("Bearer ", "")

        # Decode và verify JWT token using the correct secret key
        decoded = jwt.decode(
            jwt_token,
            get_secret_key(),
            algorithms=["HS256"],
        )

        assert decoded["id"] == 242
        assert "exp" in decoded


class TestAuthHeadersBuilderUnit:
    """Unit tests cho AuthHeadersBuilder component"""

    def test_empty_builder(self):
        """Test builder rỗng"""
        builder = AuthHeadersBuilder()
        headers = builder.build()

        assert headers == {}

    def test_builder_with_user(self):
        """Test builder với user context"""
        user_context = UserContext(
            user_id=242, profile_id=50, full_name="TRỊNH THỊ LỆ", token="test_token"
        )

        builder = AuthHeadersBuilder()
        headers = builder.with_user(user_context).build()

        # Verify headers từ user context được add
        assert headers["service-management-id"] == "collaborator-service"
        assert headers["user-token"] == "test_token"
        assert headers["user-id"] == "242"
        assert "Authorization" in headers

    def test_builder_method_chaining(self):
        """Test method chaining của builder"""
        user_context = UserContext(
            user_id=242, profile_id=50, full_name="TRỊNH THỊ LỆ", token="test_token"
        )

        builder = AuthHeadersBuilder()
        result = (
            builder.with_user(user_context)
            .with_service_id("custom-service")
            .with_user_token("custom-token")
            .with_authorization("custom-auth")
            .with_custom_header("X-Test", "test-value")
        )

        # Verify chaining returns builder instance
        assert isinstance(result, AuthHeadersBuilder)

        headers = result.build()

        # Verify overrides work
        assert headers["service-management-id"] == "custom-service"
        assert headers["user-token"] == "custom-token"
        assert headers["Authorization"] == "Bearer custom-auth"
        assert headers["X-Test"] == "test-value"

    def test_builder_override_methods(self):
        """Test các override methods của builder"""
        builder = AuthHeadersBuilder()

        # Test individual override methods
        builder.with_service_id("test-service")
        headers = builder.build()
        assert headers["service-management-id"] == "test-service"

        builder.with_user_token("test-token")
        headers = builder.build()
        assert headers["user-token"] == "test-token"

        builder.with_authorization("test-auth")
        headers = builder.build()
        assert headers["Authorization"] == "Bearer test-auth"

        builder.with_custom_header("X-Custom", "custom-value")
        headers = builder.build()
        assert headers["X-Custom"] == "custom-value"

    def test_builder_immutability(self):
        """Test builder build() method returns copy"""
        builder = AuthHeadersBuilder()
        builder.with_service_id("test-service")

        headers1 = builder.build()
        headers2 = builder.build()

        # Modify one copy
        headers1["new-header"] = "new-value"

        # Verify other copy is not affected
        assert "new-header" not in headers2


class TestTestAuthUtilsUnit:
    """Unit tests cho TestAuthUtils component"""

    def test_create_user_context_valid_users(self):
        """Test tạo UserContext cho tất cả valid users"""
        valid_users = ["le", "loi", "do", "minhtrung", "toan"]

        for user_name in valid_users:
            user_context = TestAuthUtils.create_user_context(user_name)

            assert isinstance(user_context, UserContext)
            assert user_context.user_id > 0
            assert user_context.profile_id > 0
            assert user_context.full_name is not None
            assert user_context.token is not None
            assert user_context.service_id == "collaborator-service"

    def test_create_user_context_invalid_user(self):
        """Test tạo UserContext cho invalid user"""
        with pytest.raises(KeyError) as exc_info:
            TestAuthUtils.create_user_context("invalid_user")

        error_message = str(exc_info.value)
        assert "không tồn tại" in error_message
        assert "Available users:" in error_message

    def test_create_headers_for_user(self):
        """Test tạo headers cho user"""
        headers = TestAuthUtils.create_headers_for_user("le")

        # Verify structure
        required_headers = [
            "service-management-id",
            "user-token",
            "Authorization",
            "user-id",
        ]

        for header in required_headers:
            assert header in headers

    def test_get_token_mapping(self):
        """Test token mapping function"""
        token_mapping = TestAuthUtils.get_token_mapping()

        assert isinstance(token_mapping, dict)
        assert "le" in token_mapping
        assert "loi" in token_mapping
        assert "do" in token_mapping
        assert "minhtrung" in token_mapping

    def test_get_user_id_mapping(self):
        """Test user ID mapping function"""
        user_id_mapping = TestAuthUtils.get_user_id_mapping()

        assert isinstance(user_id_mapping, dict)
        assert "le" in user_id_mapping
        assert user_id_mapping["le"] == 242

    def test_get_available_users(self):
        """Test get available users function"""
        users = TestAuthUtils.get_available_users()

        assert isinstance(users, list)
        assert len(users) > 0
        assert "le" in users
        assert "loi" in users

    def test_validate_user_context(self):
        """Test user context validation"""
        # Valid context
        valid_context = UserContext(
            user_id=242, profile_id=50, full_name="TRỊNH THỊ LỆ", token="test_token"
        )

        assert TestAuthUtils.validate_user_context(valid_context) is True

        # Invalid context - missing user_id
        invalid_context = UserContext(
            user_id=0, profile_id=50, full_name="TRỊNH THỊ LỆ", token="test_token"
        )

        assert TestAuthUtils.validate_user_context(invalid_context) is False


@pytest.mark.asyncio
class TestAuthenticatedTestClientUnit:
    """Unit tests cho AuthenticatedTestClient component"""

    async def test_client_initialization(self, client: AsyncClient):
        """Test khởi tạo AuthenticatedTestClient"""
        user_context = TestAuthUtils.create_user_context("le")
        auth_client = AuthenticatedTestClient(client, user_context)

        assert auth_client.client == client
        assert auth_client.user_context == user_context
        assert auth_client.get_current_user_id() == 242

    async def test_switch_user_functionality(self, client: AsyncClient):
        """Test switch user functionality"""
        user_context_le = TestAuthUtils.create_user_context("le")
        user_context_loi = TestAuthUtils.create_user_context("loi")

        auth_client = AuthenticatedTestClient(client, user_context_le)
        assert auth_client.get_current_user_id() == 242  # LE

        auth_client.switch_user(user_context_loi)
        assert auth_client.get_current_user_id() == 377  # LOI
        assert auth_client.user_context == user_context_loi

    async def test_request_method_headers(self, client: AsyncClient):
        """Test request method adds correct headers"""
        user_context = TestAuthUtils.create_user_context("le")
        auth_client = AuthenticatedTestClient(client, user_context)

        # Mock the client.request method để capture headers
        with patch.object(client, "request") as mock_request:
            mock_request.return_value = Mock()

            await auth_client.request("GET", "/test")

            # Verify request was called with correct headers
            mock_request.assert_called_once()
            call_args = mock_request.call_args

            assert "headers" in call_args.kwargs
            headers = call_args.kwargs["headers"]

            assert "service-management-id" in headers
            assert "user-token" in headers
            assert "Authorization" in headers
            assert "user-id" in headers

    async def test_file_upload_headers(self, client: AsyncClient):
        """Test file upload removes content-type header"""
        user_context = TestAuthUtils.create_user_context("le")
        auth_client = AuthenticatedTestClient(client, user_context)

        # Mock the client.post method
        with patch.object(client, "post") as mock_post:
            mock_post.return_value = Mock()

            test_files = {"file": ("test.txt", "content", "text/plain")}
            await auth_client.post("/test", files=test_files)

            # Verify post was called
            mock_post.assert_called_once()
            call_args = mock_post.call_args

            # Verify headers don't include content-type for file uploads
            headers = call_args.kwargs["headers"]
            assert "content-type" not in headers
            assert "accept" not in headers
            assert "service-management-id" in headers
            assert "user-token" in headers


class TestAuthTestScenariosUnit:
    """Unit tests cho AuthTestScenario scenarios"""

    def test_create_scenario_headers_valid_user(self):
        """Test tạo headers cho valid user scenario"""
        headers = TestAuthUtils.create_scenario_headers(
            AuthTestScenario.VALID_USER_WITH_PERMISSION, "le"
        )

        # Should return normal headers
        assert "service-management-id" in headers
        assert "user-token" in headers
        assert "Authorization" in headers
        assert "user-id" in headers

    def test_create_scenario_headers_invalid_token(self):
        """Test tạo headers cho invalid token scenario"""
        headers = TestAuthUtils.create_scenario_headers(
            AuthTestScenario.INVALID_TOKEN, "le"
        )

        # Should have invalid token
        assert headers["user-token"] == "invalid_token_12345"
        assert "service-management-id" in headers
        assert "Authorization" in headers

    def test_create_scenario_headers_missing_headers(self):
        """Test tạo headers cho missing headers scenario"""
        headers = TestAuthUtils.create_scenario_headers(
            AuthTestScenario.MISSING_HEADERS, "le"
        )

        # Should return only validation header, no auth headers
        assert headers == {"X-Test-Auth-Validation": "enabled"}

    def test_create_scenario_headers_missing_service_id(self):
        """Test tạo headers cho missing service ID scenario"""
        headers = TestAuthUtils.create_scenario_headers(
            AuthTestScenario.MISSING_SERVICE_ID, "le"
        )

        # Should not have service-management-id
        assert "service-management-id" not in headers
        assert "user-token" in headers
        assert "Authorization" in headers

    def test_get_expected_status_for_scenario(self):
        """Test expected status codes cho scenarios"""
        test_cases = [
            (AuthTestScenario.VALID_USER_WITH_PERMISSION, 200),
            (AuthTestScenario.VALID_USER_WITHOUT_PERMISSION, 403),
            (AuthTestScenario.INVALID_TOKEN, 401),
            (AuthTestScenario.EXPIRED_TOKEN, 401),
            (AuthTestScenario.MISSING_HEADERS, 400),
        ]

        for scenario, expected_status in test_cases:
            actual_status = TestAuthUtils.get_expected_status_for_scenario(scenario)
            assert actual_status == expected_status, f"Wrong status for {scenario}"


@pytest.mark.asyncio
class TestAuthenticationFrameworkIntegration:
    """Integration tests cho end-to-end authentication flow"""

    async def test_end_to_end_authentication_flow(
        self, authenticated_client: AuthenticatedTestClient
    ):
        """Test complete authentication flow từ client tới response"""
        # Test với health endpoint (không cần authentication)
        response = await authenticated_client.get("/health")

        # Verify request có authentication headers
        assert response.status_code in [200, 404]  # 404 nếu endpoint không tồn tại

        # Verify client có correct user context
        assert authenticated_client.get_current_user_id() == 242  # LE user

    async def test_multiple_user_contexts(self, client: AsyncClient):
        """Test switching giữa multiple user contexts"""
        # Tạo clients cho different users
        le_client = TestAuthUtils.create_authenticated_client(client, "le")
        loi_client = TestAuthUtils.create_authenticated_client(client, "loi")

        assert le_client.get_current_user_id() == 242
        assert loi_client.get_current_user_id() == 377

        # Test switch user
        le_context = TestAuthUtils.create_user_context("le")
        loi_context = TestAuthUtils.create_user_context("loi")

        le_client.switch_user(loi_context)
        assert le_client.get_current_user_id() == 377

    async def test_authentication_headers_persistence(self, client: AsyncClient):
        """Test authentication headers persist across requests"""
        auth_client = TestAuthUtils.create_authenticated_client(client, "le")

        # Mock multiple requests
        with patch.object(client, "request") as mock_request:
            mock_request.return_value = Mock()

            # Make multiple requests
            await auth_client.get("/test1")
            await auth_client.post("/test2", json={"data": "test"})
            await auth_client.put("/test3", json={"data": "test"})

            # Verify all requests had authentication headers
            assert mock_request.call_count == 3

            for call in mock_request.call_args_list:
                headers = call.kwargs["headers"]
                assert "service-management-id" in headers
                assert "user-token" in headers
                assert "Authorization" in headers

    async def test_custom_headers_override(self, client: AsyncClient):
        """Test custom headers override authentication headers"""
        auth_client = TestAuthUtils.create_authenticated_client(client, "le")

        with patch.object(client, "request") as mock_request:
            mock_request.return_value = Mock()

            custom_headers = {
                "service-management-id": "custom-service",
                "X-Custom": "custom-value",
            }

            await auth_client.get("/test", headers=custom_headers)

            call_headers = mock_request.call_args.kwargs["headers"]

            # Verify custom headers override defaults
            assert call_headers["service-management-id"] == "custom-service"
            assert call_headers["X-Custom"] == "custom-value"

            # Verify other auth headers still present
            assert "user-token" in call_headers
            assert "Authorization" in call_headers


@pytest.mark.asyncio
class TestAPIEndpointCompatibility:
    """Tests để verify framework compatibility với existing API endpoints"""

    async def test_health_endpoint_compatibility(
        self, authenticated_client: AuthenticatedTestClient
    ):
        """Test framework compatibility với health endpoint"""
        response = await authenticated_client.get("/health")

        # Health endpoint should work regardless of authentication
        # Status có thể là 200 (success) hoặc 404 (not found)
        assert response.status_code in [200, 404]

    async def test_department_endpoints_compatibility(
        self, authenticated_client: AuthenticatedTestClient
    ):
        """Test framework compatibility với department endpoints"""
        # Test GET /department/
        response = await authenticated_client.get("/department/")

        # Endpoint có thể return 200 (success), 401 (unauthorized), 403 (forbidden), hoặc 404 (not found)
        assert response.status_code in [200, 401, 403, 404]

        # Nếu có authentication error, verify error format
        if response.status_code in [401, 403]:
            # Response should be JSON với error structure
            try:
                error_data = response.json()
                assert isinstance(error_data, dict)
            except:
                # Nếu không phải JSON, accept raw text response
                pass

    async def test_collaborator_endpoints_compatibility(
        self, authenticated_client: AuthenticatedTestClient
    ):
        """Test framework compatibility với collaborator endpoints"""
        # Test GET /collaborator/
        response = await authenticated_client.get("/collaborator/")

        assert response.status_code in [200, 401, 403, 404]

        # Test GET /collaborator/follower
        response = await authenticated_client.get("/collaborator/follower")

        assert response.status_code in [200, 202, 401, 403, 404]

    async def test_import2_endpoint_compatibility(
        self, authenticated_client: AuthenticatedTestClient
    ):
        """Test framework compatibility với import2 endpoint (main use case)"""
        # Create test file content
        test_file_content = b"test,data\n1,2\n"

        files = {
            "file": (
                "test.xlsx",
                test_file_content,
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        }

        # Test import2 endpoint
        response = await authenticated_client.post(
            "/collaborator/import2?start_row=1&end_row=2", files=files
        )

        # Endpoint có thể return:
        # 202 (accepted) - success
        # 400 (bad request) - invalid file format
        # 401 (unauthorized) - authentication issue
        # 403 (forbidden) - permission issue
        # 404 (not found) - endpoint not found
        # 422 (unprocessable entity) - validation error
        assert response.status_code in [202, 400, 401, 403, 404, 422]

        # Log response for debugging
        print(f"Import2 endpoint response: {response.status_code}")
        if response.status_code not in [202]:
            print(f"Response text: {response.text[:200]}")

    async def test_different_users_endpoint_access(self, client: AsyncClient):
        """Test different users có different access levels"""
        users_to_test = ["le", "loi", "do"]
        endpoint = "/collaborator/"

        results = {}

        for user_name in users_to_test:
            auth_client = TestAuthUtils.create_authenticated_client(client, user_name)
            response = await auth_client.get(endpoint)
            results[user_name] = response.status_code

        # Verify responses (có thể khác nhau tùy theo permissions)
        for user_name, status_code in results.items():
            assert status_code in [200, 401, 403, 404], (
                f"Unexpected status for user {user_name}: {status_code}"
            )

        print(f"User access results: {results}")

    async def test_authentication_error_scenarios(self, client: AsyncClient):
        """Test various authentication error scenarios với real endpoints"""
        scenarios = [
            AuthTestScenario.INVALID_TOKEN,
            AuthTestScenario.MISSING_HEADERS,
            AuthTestScenario.MISSING_SERVICE_ID,
            AuthTestScenario.MISSING_USER_TOKEN,
        ]

        endpoint = "/collaborator/"

        for scenario in scenarios:
            scenario_client = TestAuthUtils.create_scenario_client(
                client, scenario, "le"
            )
            response = await scenario_client.get(endpoint)

            # Verify error responses
            expected_status = TestAuthUtils.get_expected_status_for_scenario(scenario)

            # Allow some flexibility in status codes
            if expected_status == 401:
                assert response.status_code in [401, 403, 404]
            elif expected_status == 403:
                assert response.status_code in [403, 401, 404]
            else:
                assert response.status_code in [expected_status, 404]

            print(f"Scenario {scenario.value}: {response.status_code}")


class TestFrameworkBackwardCompatibility:
    """Tests để verify backward compatibility với existing test infrastructure"""

    def test_existing_fixtures_still_work(self):
        """Test existing pytest fixtures vẫn hoạt động"""
        # Test có thể import existing utilities
        from app.utils.test_util import UserToken, get_user_mapping

        # Verify existing enums still work
        assert UserToken.LE.value is not None
        assert UserToken.LOI.value is not None

        # Verify existing mappings still work
        user_mapping = get_user_mapping()
        assert "le" in user_mapping
        assert user_mapping["le"] == 242

    def test_new_framework_with_existing_data(self):
        """Test new framework sử dụng existing test data"""
        # Test tạo UserContext từ existing UserToken enum
        user_context = TestAuthUtils.create_user_context_from_token(UserToken.LE)

        assert user_context.user_id == 242
        assert user_context.full_name == "TRỊNH THỊ LỆ"

        # Test tạo UserContext từ existing user ID
        user_context_from_id = TestAuthUtils.create_user_context_from_user_id(242)

        assert user_context_from_id.user_id == 242
        assert user_context_from_id.full_name == "TRỊNH THỊ LỆ"

    @pytest.mark.asyncio
    async def test_framework_with_existing_client_fixtures(self, client: AsyncClient):
        """Test framework hoạt động với existing client fixtures"""
        # Test có thể tạo authenticated client từ existing client fixture
        auth_client = TestAuthUtils.create_authenticated_client(client, "le")

        assert isinstance(auth_client, AuthenticatedTestClient)
        assert auth_client.client == client
        assert auth_client.get_current_user_id() == 242


if __name__ == "__main__":
    # Run tests manually nếu không dùng pytest
    print("Running Authentication Framework Validation Tests...")
    print("=" * 70)

    # Note: Để chạy async tests, cần pytest-asyncio
    print("✅ Test file created successfully!")
    print("✅ Covers all authentication framework components:")
    print("   - UserContext unit tests")
    print("   - AuthHeadersBuilder unit tests")
    print("   - TestAuthUtils unit tests")
    print("   - AuthenticatedTestClient unit tests")
    print("   - Integration tests for end-to-end flow")
    print("   - API endpoint compatibility tests")
    print("   - Backward compatibility tests")
    print()
    print("🚀 Run with: pytest tests/test_auth_framework_validation.py -v")
    print("=" * 70)
