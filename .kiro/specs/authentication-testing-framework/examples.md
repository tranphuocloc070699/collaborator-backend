# Authentication Testing Framework - Ví dụ sử dụng

## Ví dụ cơ bản

### 1. Test endpoint đơn giản với authentication

```python
import pytest
from tests.utils.auth_utils import TestAuthUtils, AuthTestAssertions

class TestBasicAuthentication:
    async def test_protected_endpoint_with_valid_user(self, client):
        """Test endpoint được bảo vệ với user hợp lệ"""
        # Tạo authenticated client
        auth_client = TestAuthUtils.create_authenticated_client(client, "le")

        # Gửi request
        response = await auth_client.get("/api/protected-data")

        # Kiểm tra kết quả
        AuthTestAssertions.assert_success(response)
        assert response.json()["code"] == "SUCCESS"

    async def test_protected_endpoint_without_auth(self, client):
        """Test endpoint được bảo vệ mà không có authentication"""
        response = await client.get("/api/protected-data")

        # Expect 401 Unauthorized
        AuthTestAssertions.assert_unauthorized(response)
```

### 2. Test với multiple users và permissions

```python
class TestUserPermissions:
    async def test_admin_can_access_admin_endpoint(self, client):
        """Test admin có thể truy cập admin endpoints"""
        admin_client = TestAuthUtils.create_authenticated_client(client, "admin")

        response = await admin_client.get("/admin/users")

        assert response.status_code == 200
        data = response.json()
        assert data["code"] == "SUCCESS"
        assert "users" in data["data"]

    async def test_regular_user_cannot_access_admin_endpoint(self, client):
        """Test user thường không thể truy cập admin endpoints"""
        user_client = TestAuthUtils.create_authenticated_client(client, "regular_user")

        response = await user_client.get("/admin/users")

        AuthTestAssertions.assert_forbidden(response)

    async def test_le_user_can_import_collaborators(self, client):
        """Test user TRỊNH THỊ LỆ có thể import collaborators"""
        le_client = TestAuthUtils.create_authenticated_client(client, "le")

        # Chuẩn bị test file
        test_data = b"STT,Ho va ten,CCCD\n1,Nguyen Van A,123456789\n2,Tran Thi B,987654321"
        files = {
            "file": ("test_collaborators.csv", test_data, "text/csv")
        }

        response = await le_client.post(
            "/collaborator/import2?start_row=1&end_row=3",
            files=files
        )

        assert response.status_code == 202
        result = response.json()
        assert result["code"] == "SUCCESS"
        assert "task_id" in result["data"]
```

## Ví dụ nâng cao

### 3. Test với custom headers và builder pattern

```python
from tests.utils.auth_utils import AuthHeadersBuilder

class TestCustomAuthentication:
    async def test_with_custom_service_id(self, client):
        """Test với service ID tùy chỉnh"""
        user_context = TestAuthUtils.get_user_context("le")

        # Sử dụng builder pattern để tạo custom headers
        headers = (AuthHeadersBuilder()
                  .with_user(user_context)
                  .with_service_id("custom-service-id")
                  .build())

        response = await client.post(
            "/api/service-specific-endpoint",
            headers=headers,
            json={"action": "test"}
        )

        assert response.status_code == 200

    async def test_with_additional_headers(self, client):
        """Test với headers bổ sung"""
        user_context = TestAuthUtils.get_user_context("admin")

        # Tạo base headers
        auth_headers = user_context.get_auth_headers()

        # Thêm custom headers
        custom_headers = {
            **auth_headers,
            "X-Request-ID": "test-request-123",
            "X-Client-Version": "1.0.0"
        }

        response = await client.get(
            "/api/versioned-endpoint",
            headers=custom_headers
        )

        assert response.status_code == 200
```

### 4. Test file upload scenarios

```python
class TestFileUploadAuthentication:
    async def test_excel_file_upload_success(self, client):
        """Test upload file Excel thành công"""
        auth_client = TestAuthUtils.create_authenticated_client(client, "le")

        # Tạo mock Excel file content
        excel_content = b"PK\x03\x04..."  # Mock Excel binary content
        files = {
            "file": (
                "collaborators.xlsx",
                excel_content,
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        }

        response = await auth_client.post(
            "/collaborator/import2?start_row=2&end_row=100",
            files=files
        )

        assert response.status_code == 202
        result = response.json()
        assert result["code"] == "SUCCESS"
        assert "task_id" in result["data"]

    async def test_csv_file_upload_success(self, client):
        """Test upload file CSV thành công"""
        auth_client = TestAuthUtils.create_authenticated_client(client, "admin")

        csv_content = """STT,Ho va ten,So CCCD,Ngay sinh,Gioi tinh
1,Nguyen Van A,123456789012,01/01/1990,Nam
2,Tran Thi B,987654321098,15/05/1985,Nu
3,Le Van C,456789123456,20/12/1992,Nam"""

        files = {
            "file": ("test_data.csv", csv_content.encode(), "text/csv")
        }

        response = await auth_client.post(
            "/collaborator/import2?start_row=2&end_row=4",
            files=files
        )

        assert response.status_code == 202

    async def test_file_upload_without_permission(self, client):
        """Test upload file mà không có quyền"""
        # Sử dụng user không có quyền import
        user_client = TestAuthUtils.create_authenticated_client(client, "viewer_user")

        files = {
            "file": ("test.csv", b"test,data\n1,value", "text/csv")
        }

        response = await user_client.post(
            "/collaborator/import2?start_row=1&end_row=2",
            files=files
        )

        AuthTestAssertions.assert_forbidden(response)

    async def test_file_upload_invalid_format(self, client):
        """Test upload file với format không hợp lệ"""
        auth_client = TestAuthUtils.create_authenticated_client(client, "le")

        # Upload text file thay vì Excel/CSV
        files = {
            "file": ("invalid.txt", b"This is not a valid format", "text/plain")
        }

        response = await auth_client.post(
            "/collaborator/import2?start_row=1&end_row=10",
            files=files
        )

        # Expect validation error
        assert response.status_code == 400
        result = response.json()
        assert result["code"] == "VALIDATION_ERROR"
```

### 5. Test authentication scenarios comprehensive

```python
class TestAuthenticationScenarios:
    async def test_valid_token_valid_permissions(self, client):
        """Scenario: Token hợp lệ, user có quyền"""
        auth_client = TestAuthUtils.create_authenticated_client(client, "admin")

        response = await auth_client.get("/admin/system-config")

        AuthTestAssertions.assert_success(response)
        assert response.json()["code"] == "SUCCESS"

    async def test_valid_token_invalid_permissions(self, client):
        """Scenario: Token hợp lệ, user không có quyền"""
        auth_client = TestAuthUtils.create_authenticated_client(client, "regular_user")

        response = await auth_client.get("/admin/system-config")

        AuthTestAssertions.assert_forbidden(response)

    async def test_invalid_token(self, client):
        """Scenario: Token không hợp lệ"""
        headers = {
            "Authorization": "Bearer invalid_token_here",
            "service-management-id": "collaborator-service",
            "user-token": "some_user_token"
        }

        response = await client.get("/api/protected-endpoint", headers=headers)

        AuthTestAssertions.assert_unauthorized(response)

    async def test_expired_token(self, client):
        """Scenario: Token đã hết hạn"""
        # Tạo token với thời gian hết hạn trong quá khứ
        from app.utils import generate_token, get_secret_key
        import time

        expired_payload = {
            "id": 1,
            "exp": int(time.time()) - 3600  # Hết hạn 1 giờ trước
        }
        expired_token = generate_token(expired_payload, get_secret_key())

        headers = {
            "Authorization": f"Bearer {expired_token}",
            "service-management-id": "collaborator-service",
            "user-token": "user_token_here"
        }

        response = await client.get("/api/protected-endpoint", headers=headers)

        AuthTestAssertions.assert_unauthorized(response)

    async def test_missing_authorization_header(self, client):
        """Scenario: Thiếu Authorization header"""
        headers = {
            "service-management-id": "collaborator-service",
            "user-token": "user_token_here"
            # Missing Authorization header
        }

        response = await client.get("/api/protected-endpoint", headers=headers)

        assert response.status_code in [400, 401]  # Có thể là 400 hoặc 401

    async def test_missing_service_id_header(self, client):
        """Scenario: Thiếu service-management-id header"""
        user_context = TestAuthUtils.get_user_context("le")
        headers = user_context.get_auth_headers()

        # Remove service-management-id
        del headers["service-management-id"]

        response = await client.get("/api/protected-endpoint", headers=headers)

        assert response.status_code in [400, 401]

    async def test_missing_user_token_header(self, client):
        """Scenario: Thiếu user-token header"""
        user_context = TestAuthUtils.get_user_context("le")
        headers = user_context.get_auth_headers()

        # Remove user-token
        del headers["user-token"]

        response = await client.get("/api/protected-endpoint", headers=headers)

        assert response.status_code in [400, 401]
```

## Ví dụ với pytest fixtures

### 6. Sử dụng fixtures cho authenticated clients

```python
# conftest.py
import pytest
from tests.utils.auth_utils import TestAuthUtils

@pytest.fixture
async def auth_client_le(client):
    """Authenticated client cho user TRỊNH THỊ LỆ"""
    return TestAuthUtils.create_authenticated_client(client, "le")

@pytest.fixture
async def auth_client_admin(client):
    """Authenticated client cho user admin"""
    return TestAuthUtils.create_authenticated_client(client, "admin")

@pytest.fixture
async def auth_client_regular(client):
    """Authenticated client cho user thường"""
    return TestAuthUtils.create_authenticated_client(client, "regular_user")

@pytest.fixture
async def auth_client_viewer(client):
    """Authenticated client cho user chỉ xem"""
    return TestAuthUtils.create_authenticated_client(client, "viewer_user")

# test_with_fixtures.py
class TestWithFixtures:
    async def test_le_import_permission(self, auth_client_le):
        """Test quyền import của user LỆ"""
        files = {"file": ("test.csv", b"test,data", "text/csv")}
        response = await auth_client_le.post("/collaborator/import2", files=files)
        assert response.status_code == 202

    async def test_admin_user_management(self, auth_client_admin):
        """Test quản lý user của admin"""
        response = await auth_client_admin.get("/admin/users")
        assert response.status_code == 200

    async def test_regular_user_limited_access(self, auth_client_regular):
        """Test quyền hạn chế của user thường"""
        response = await auth_client_regular.get("/admin/users")
        AuthTestAssertions.assert_forbidden(response)

    async def test_viewer_read_only_access(self, auth_client_viewer):
        """Test quyền chỉ đọc của viewer"""
        # Có thể đọc data
        response = await auth_client_viewer.get("/api/collaborators")
        assert response.status_code == 200

        # Không thể tạo mới
        response = await auth_client_viewer.post("/api/collaborators", json={})
        AuthTestAssertions.assert_forbidden(response)
```

### 7. Test integration với database

```python
class TestAuthenticationWithDatabase:
    async def test_user_data_access_with_auth(self, auth_client_le, db_session):
        """Test truy cập data với authentication và database"""
        # Tạo test data trong database
        from app.db_models import Collaborator

        test_collaborator = Collaborator(
            full_name="Test User",
            cccd="123456789012",
            created_by=1  # User ID của LỆ
        )
        db_session.add(test_collaborator)
        await db_session.commit()

        # Test truy cập data
        response = await auth_client_le.get(f"/api/collaborators/{test_collaborator.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["data"]["full_name"] == "Test User"

    async def test_user_cannot_access_others_data(self, auth_client_regular, db_session):
        """Test user không thể truy cập data của người khác"""
        # Tạo data thuộc về user khác
        from app.db_models import Collaborator

        other_user_data = Collaborator(
            full_name="Other User Data",
            cccd="999888777666",
            created_by=999  # User ID khác
        )
        db_session.add(other_user_data)
        await db_session.commit()

        # Test truy cập bị từ chối
        response = await auth_client_regular.get(f"/api/collaborators/{other_user_data.id}")

        AuthTestAssertions.assert_forbidden(response)
```

### 8. Test error handling và edge cases

```python
class TestAuthenticationEdgeCases:
    async def test_malformed_authorization_header(self, client):
        """Test với Authorization header không đúng format"""
        headers = {
            "Authorization": "InvalidFormat token_here",  # Không có "Bearer "
            "service-management-id": "collaborator-service",
            "user-token": "user_token"
        }

        response = await client.get("/api/protected-endpoint", headers=headers)
        AuthTestAssertions.assert_unauthorized(response)

    async def test_empty_authorization_header(self, client):
        """Test với Authorization header rỗng"""
        headers = {
            "Authorization": "",
            "service-management-id": "collaborator-service",
            "user-token": "user_token"
        }

        response = await client.get("/api/protected-endpoint", headers=headers)
        AuthTestAssertions.assert_unauthorized(response)

    async def test_very_long_token(self, client):
        """Test với token rất dài"""
        long_token = "a" * 10000  # Token 10k characters
        headers = {
            "Authorization": f"Bearer {long_token}",
            "service-management-id": "collaborator-service",
            "user-token": "user_token"
        }

        response = await client.get("/api/protected-endpoint", headers=headers)
        # Có thể là 400 (Bad Request) hoặc 401 (Unauthorized)
        assert response.status_code in [400, 401]

    async def test_special_characters_in_headers(self, client):
        """Test với ký tự đặc biệt trong headers"""
        headers = {
            "Authorization": "Bearer token_with_special_chars_!@#$%",
            "service-management-id": "service-with-special-chars-!@#",
            "user-token": "user_token_with_unicode_ñáéíóú"
        }

        response = await client.get("/api/protected-endpoint", headers=headers)
        # Expect validation error
        assert response.status_code in [400, 401]

    async def test_concurrent_requests_same_user(self, auth_client_le):
        """Test multiple requests đồng thời với cùng user"""
        import asyncio

        async def make_request():
            return await auth_client_le.get("/api/collaborators")

        # Gửi 5 requests đồng thời
        tasks = [make_request() for _ in range(5)]
        responses = await asyncio.gather(*tasks)

        # Tất cả requests đều thành công
        for response in responses:
            assert response.status_code == 200

    async def test_request_after_user_disabled(self, client, db_session):
        """Test request sau khi user bị disable"""
        # Tạo authenticated client
        auth_client = TestAuthUtils.create_authenticated_client(client, "regular_user")

        # Request đầu tiên thành công
        response = await auth_client.get("/api/collaborators")
        assert response.status_code == 200

        # Disable user trong database (mock)
        # Trong thực tế, cần update user status trong DB

        # Request thứ hai có thể thất bại tùy thuộc vào implementation
        response = await auth_client.get("/api/collaborators")
        # Kết quả phụ thuộc vào cách system handle disabled users
```

## Ví dụ debugging và troubleshooting

### 9. Debug authentication issues

```python
class TestAuthenticationDebugging:
    async def test_debug_headers_generation(self, client):
        """Debug utility để kiểm tra headers được tạo"""
        user_context = TestAuthUtils.get_user_context("le")
        headers = user_context.get_auth_headers()

        print("=== DEBUG: Generated Headers ===")
        for key, value in headers.items():
            print(f"{key}: {value}")

        # Verify headers có đủ thông tin cần thiết
        required_headers = [
            "service-management-id",
            "user-token",
            "Authorization",
            "user-id"
        ]

        for header in required_headers:
            assert header in headers, f"Missing required header: {header}"
            assert headers[header], f"Empty value for header: {header}"

    async def test_debug_token_validation(self, client):
        """Debug token validation process"""
        from app.utils import generate_token, get_secret_key
        import time

        # Tạo token manually
        user_id = 1
        payload = {
            "id": user_id,
            "exp": int(time.time()) + 3600  # 1 hour from now
        }
        secret_key = get_secret_key()
        token = generate_token(payload, secret_key)

        print(f"=== DEBUG: Token Generation ===")
        print(f"User ID: {user_id}")
        print(f"Payload: {payload}")
        print(f"Secret Key: {secret_key[:10]}...")  # Only show first 10 chars
        print(f"Generated Token: {token[:50]}...")  # Only show first 50 chars

        # Test token
        headers = {"Authorization": f"Bearer {token}"}
        response = await client.get("/api/protected-endpoint", headers=headers)

        print(f"Response Status: {response.status_code}")
        if response.status_code != 200:
            print(f"Response Body: {response.text}")

    async def test_debug_middleware_flow(self, client):
        """Debug authentication middleware flow"""
        auth_client = TestAuthUtils.create_authenticated_client(client, "le")

        # Add debug logging để trace middleware flow
        import logging
        logging.basicConfig(level=logging.DEBUG)

        response = await auth_client.get("/api/protected-endpoint")

        print(f"=== DEBUG: Middleware Flow ===")
        print(f"Final Response Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")

        if hasattr(response, 'request'):
            print(f"Request Headers: {dict(response.request.headers)}")
```

### 10. Performance testing với authentication

```python
class TestAuthenticationPerformance:
    async def test_authentication_overhead(self, client):
        """Test performance overhead của authentication"""
        import time

        # Test without authentication
        start_time = time.time()
        response = await client.get("/api/public-endpoint")
        no_auth_time = time.time() - start_time

        # Test with authentication
        auth_client = TestAuthUtils.create_authenticated_client(client, "le")
        start_time = time.time()
        response = await auth_client.get("/api/protected-endpoint")
        auth_time = time.time() - start_time

        print(f"No Auth Time: {no_auth_time:.4f}s")
        print(f"With Auth Time: {auth_time:.4f}s")
        print(f"Overhead: {auth_time - no_auth_time:.4f}s")

        # Authentication overhead should be reasonable (< 100ms)
        assert (auth_time - no_auth_time) < 0.1

    async def test_multiple_users_performance(self, client):
        """Test performance với multiple users"""
        import time
        import asyncio

        users = ["le", "admin", "regular_user", "viewer_user"]

        async def test_user_request(user_name):
            auth_client = TestAuthUtils.create_authenticated_client(client, user_name)
            start_time = time.time()
            response = await auth_client.get("/api/collaborators")
            end_time = time.time()
            return user_name, response.status_code, end_time - start_time

        # Test all users concurrently
        tasks = [test_user_request(user) for user in users]
        results = await asyncio.gather(*tasks)

        print("=== Performance Results ===")
        for user, status, duration in results:
            print(f"{user}: {status} ({duration:.4f}s)")

        # All requests should complete within reasonable time
        for user, status, duration in results:
            assert duration < 1.0, f"Request for {user} took too long: {duration}s"
```

## Kết luận

Các ví dụ trên minh họa cách sử dụng Authentication Testing Framework trong nhiều scenarios khác nhau:

1. **Basic Authentication**: Test cơ bản với authenticated clients
2. **Permission Testing**: Test phân quyền giữa các users khác nhau
3. **File Upload**: Test upload files với authentication
4. **Error Scenarios**: Test các trường hợp lỗi và edge cases
5. **Integration Testing**: Test với database và external dependencies
6. **Debugging**: Utilities để debug authentication issues
7. **Performance**: Test performance impact của authentication

Framework cung cấp flexibility để handle các use cases phức tạp trong khi maintain consistency và ease of use cho developers.
