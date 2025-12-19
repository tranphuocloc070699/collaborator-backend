# Authentication Testing Framework - Tài liệu hướng dẫn

## Tổng quan

Authentication Testing Framework là một bộ công cụ được thiết kế để hỗ trợ việc test các API endpoints với authentication headers chính xác. Framework này giải quyết vấn đề test trực tiếp các endpoints có yêu cầu phân quyền mà không cần phải bypass authentication middleware.

### Vấn đề được giải quyết

- **Vấn đề chính**: API endpoints trả về 403 Forbidden mặc dù sử dụng token của user có quyền
- **Nguyên nhân**: Test framework cũ không xử lý đúng các headers authentication cần thiết
- **Giải pháp**: Cung cấp utilities để tạo test clients với authentication headers được cấu hình sẵn

### Kiến trúc tổng quan

```mermaid
graph TD
    A[Test Case] --> B[AuthenticatedTestClient]
    B --> C[UserContext]
    C --> D[AuthHeadersBuilder]
    D --> E[Authentication Headers]
    E --> F[API Request]
    F --> G[Auth Middleware]
    G --> H[API Endpoint]
```

## Cài đặt và thiết lập

### 1. Import các components cần thiết

```python
from tests.utils.auth_utils import (
    TestAuthUtils,
    AuthenticatedTestClient,
    UserContext,
    AuthHeadersBuilder,
    AuthTestScenario,
    AuthTestAssertions
)
```

### 2. Sử dụng trong pytest fixtures

```python
# conftest.py
@pytest.fixture
async def authenticated_client_le(client):
    """Tạo authenticated client cho user TRỊNH THỊ LỆ"""
    return TestAuthUtils.create_authenticated_client(client, "le")

@pytest.fixture
async def authenticated_client_admin(client):
    """Tạo authenticated client cho user admin"""
    return TestAuthUtils.create_authenticated_client(client, "admin")
```

## Các components chính

### 1. UserContext

`UserContext` là dataclass chứa thông tin user và tạo authentication headers.

```python
@dataclass
class UserContext:
    user_id: int
    profile_id: int
    full_name: str
    token: str
    service_id: str = "collaborator-service"

    def get_auth_headers(self) -> Dict[str, str]:
        """Tạo authentication headers cho user này"""
        return {
            "service-management-id": self.service_id,
            "user-token": self.token,
            "Authorization": f"Bearer {self._get_auth_token()}",
            "user-id": str(self.user_id)
        }
```

### 2. AuthenticatedTestClient

Wrapper cho AsyncClient với authentication headers tự động.

```python
class AuthenticatedTestClient:
    def __init__(self, base_client: AsyncClient, user_context: UserContext):
        self.client = base_client
        self.user_context = user_context

    async def post(self, url: str, **kwargs) -> Response:
        """POST request với authentication headers"""
        return await self.request("POST", url, **kwargs)

    async def get(self, url: str, **kwargs) -> Response:
        """GET request với authentication headers"""
        return await self.request("GET", url, **kwargs)
```

### 3. AuthHeadersBuilder

Builder pattern để tạo authentication headers linh hoạt.

```python
class AuthHeadersBuilder:
    def __init__(self):
        self.headers = {}

    def with_user(self, user: UserContext) -> 'AuthHeadersBuilder':
        """Set user context"""
        self.headers.update(user.get_auth_headers())
        return self

    def with_service_id(self, service_id: str) -> 'AuthHeadersBuilder':
        """Override service management ID"""
        self.headers["service-management-id"] = service_id
        return self

    def build(self) -> Dict[str, str]:
        """Build final headers dictionary"""
        return self.headers.copy()
```

## Hướng dẫn sử dụng

### 1. Test cơ bản với authenticated client

```python
class TestCollaboratorAPI:
    async def test_import2_with_valid_user(self, authenticated_client_le):
        """Test import2 endpoint với user có quyền"""
        # Chuẩn bị file test
        test_file = ("test.xlsx", file_content, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

        # Gửi request
        response = await authenticated_client_le.post(
            "/collaborator/import2?start_row=1&end_row=111",
            files={"file": test_file}
        )

        # Kiểm tra kết quả
        assert response.status_code == 202
        assert response.json()["code"] == "SUCCESS"
```

### 2. Test với multiple users

```python
class TestPermissions:
    async def test_different_users_access(self, client):
        """Test quyền truy cập của các users khác nhau"""

        # User có quyền
        admin_client = TestAuthUtils.create_authenticated_client(client, "admin")
        response = await admin_client.get("/protected-endpoint")
        assert response.status_code == 200

        # User không có quyền
        user_client = TestAuthUtils.create_authenticated_client(client, "regular_user")
        response = await user_client.get("/protected-endpoint")
        assert response.status_code == 403
```

### 3. Test với custom headers

```python
class TestCustomAuth:
    async def test_with_custom_service_id(self, client):
        """Test với service ID tùy chỉnh"""

        # Tạo headers với builder pattern
        headers = (AuthHeadersBuilder()
                  .with_user(TestAuthUtils.get_user_context("le"))
                  .with_service_id("custom-service")
                  .build())

        response = await client.post(
            "/api/endpoint",
            headers=headers,
            json={"data": "test"}
        )

        assert response.status_code == 200
```

### 4. Test authentication scenarios

```python
class TestAuthScenarios:
    async def test_valid_user_with_permission(self, client):
        """Test user hợp lệ có quyền truy cập"""
        auth_client = TestAuthUtils.create_authenticated_client(client, "admin")
        response = await auth_client.get("/admin/users")

        AuthTestAssertions.assert_success(response)
        assert response.status_code == 200

    async def test_valid_user_without_permission(self, client):
        """Test user hợp lệ nhưng không có quyền"""
        auth_client = TestAuthUtils.create_authenticated_client(client, "regular_user")
        response = await auth_client.get("/admin/users")

        AuthTestAssertions.assert_forbidden(response)

    async def test_invalid_token(self, client):
        """Test với token không hợp lệ"""
        headers = {"Authorization": "Bearer invalid_token"}
        response = await client.get("/protected-endpoint", headers=headers)

        AuthTestAssertions.assert_unauthorized(response)

    async def test_missing_headers(self, client):
        """Test với headers bị thiếu"""
        response = await client.get("/protected-endpoint")

        # Có thể là 401 hoặc 400 tùy thuộc vào implementation
        assert response.status_code in [400, 401]
```

### 5. Test file upload với authentication

```python
class TestFileUpload:
    async def test_upload_with_auth(self, authenticated_client_le):
        """Test upload file với authentication"""

        # Chuẩn bị file
        file_content = b"test,data\n1,value1\n2,value2"
        files = {
            "file": ("test.csv", file_content, "text/csv")
        }

        # Upload với authentication
        response = await authenticated_client_le.post(
            "/collaborator/import2?start_row=1&end_row=10",
            files=files
        )

        # Kiểm tra response
        assert response.status_code == 202
        result = response.json()
        assert result["code"] == "SUCCESS"
        assert "task_id" in result["data"]
```

## API Reference

### TestAuthUtils

Utility class cung cấp các helper methods cho authentication testing.

#### Methods

- `create_authenticated_client(base_client: AsyncClient, user_name: str) -> AuthenticatedTestClient`

  - Tạo authenticated client cho user cụ thể
  - **Parameters**:
    - `base_client`: AsyncClient instance
    - `user_name`: Tên user (le, admin, regular_user, etc.)
  - **Returns**: AuthenticatedTestClient instance

- `get_user_context(user_name: str) -> UserContext`
  - Lấy user context từ test data
  - **Parameters**: `user_name`: Tên user
  - **Returns**: UserContext instance

### AuthTestAssertions

Helper class cho các assertions thường dùng trong authentication testing.

#### Methods

- `assert_success(response: Response)`

  - Assert response thành công (2xx status codes)

- `assert_unauthorized(response: Response)`

  - Assert response 401 Unauthorized

- `assert_forbidden(response: Response)`

  - Assert response 403 Forbidden

- `assert_bad_request(response: Response)`
  - Assert response 400 Bad Request

### AuthTestScenario

Enum định nghĩa các test scenarios cho authentication.

#### Values

- `VALID_USER_WITH_PERMISSION`: User hợp lệ có quyền
- `VALID_USER_WITHOUT_PERMISSION`: User hợp lệ không có quyền
- `INVALID_TOKEN`: Token không hợp lệ
- `EXPIRED_TOKEN`: Token hết hạn
- `MISSING_HEADERS`: Thiếu headers cần thiết

## Troubleshooting Guide

### Vấn đề thường gặp

#### 1. 403 Forbidden mặc dù user có quyền

**Triệu chứng**: API trả về 403 Forbidden ngay cả khi sử dụng user có quyền truy cập.

**Nguyên nhân có thể**:

- Headers authentication không đúng format
- Service ID không khớp với endpoint
- User token không được tạo đúng cách

**Giải pháp**:

```python
# Kiểm tra headers được tạo
user_context = TestAuthUtils.get_user_context("le")
headers = user_context.get_auth_headers()
print("Generated headers:", headers)

# Đảm bảo có đủ headers cần thiết
expected_headers = [
    "service-management-id",
    "user-token",
    "Authorization",
    "user-id"
]
for header in expected_headers:
    assert header in headers, f"Missing header: {header}"
```

#### 2. 401 Unauthorized với token hợp lệ

**Triệu chứng**: Nhận 401 mặc dù token được tạo từ user data hợp lệ.

**Nguyên nhân có thể**:

- Token generation logic không đúng
- AUTH_SECRET_KEY không khớp
- Token format không đúng

**Giải pháp**:

```python
# Debug token generation
from app.utils import generate_token, get_secret_key

user_id = 1
secret_key = get_secret_key()
token = generate_token({"id": user_id, "exp": int(time.time()) + 3600}, secret_key)
print(f"Generated token: {token}")

# Verify token trong headers
headers = {"Authorization": f"Bearer {token}"}
response = await client.get("/protected-endpoint", headers=headers)
print(f"Response status: {response.status_code}")
```

#### 3. Test client không gửi headers

**Triệu chứng**: Headers không được gửi cùng với request.

**Nguyên nhân có thể**:

- Sử dụng sai method của test client
- Headers bị override bởi kwargs khác

**Giải pháp**:

```python
# Kiểm tra headers trước khi gửi request
async def debug_request(client, method, url, **kwargs):
    headers = kwargs.get('headers', {})
    print(f"Request headers: {headers}")
    return await client.request(method, url, **kwargs)

# Sử dụng AuthenticatedTestClient đúng cách
auth_client = TestAuthUtils.create_authenticated_client(client, "le")
response = await auth_client.post("/api/endpoint", json={"data": "test"})
```

#### 4. Dependency override conflicts

**Triệu chứng**: Authentication middleware bị bypass hoàn toàn, không test được logic phân quyền.

**Nguyên nhân có thể**:

- Dependency override cho `check_permission_middleware` vẫn đang active
- Test environment settings không đúng

**Giải pháp**:

```python
# Tắt dependency override khi cần test authentication
def test_with_real_auth(client):
    # Remove override nếu có
    if hasattr(app, 'dependency_overrides'):
        app.dependency_overrides.clear()

    # Sử dụng authenticated client
    auth_client = TestAuthUtils.create_authenticated_client(client, "le")
    response = await auth_client.get("/protected-endpoint")

    # Restore override sau test nếu cần
    # app.dependency_overrides[check_permission_middleware] = mock_middleware
```

#### 5. File upload authentication issues

**Triệu chứng**: File upload endpoints trả về authentication errors.

**Nguyên nhân có thể**:

- Content-Type headers conflict với authentication headers
- Multipart form data không được xử lý đúng

**Giải pháp**:

```python
# Đảm bảo headers được merge đúng cách
async def test_file_upload_debug(authenticated_client):
    files = {"file": ("test.xlsx", file_content, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")}

    # Log headers trước khi gửi
    print("Auth headers:", authenticated_client.user_context.get_auth_headers())

    response = await authenticated_client.post(
        "/collaborator/import2?start_row=1&end_row=111",
        files=files
    )

    print(f"Response: {response.status_code} - {response.text}")
```

### Debug utilities

#### 1. Headers inspector

```python
def inspect_auth_headers(user_name: str):
    """Debug utility để kiểm tra headers được tạo"""
    user_context = TestAuthUtils.get_user_context(user_name)
    headers = user_context.get_auth_headers()

    print(f"User: {user_name}")
    print(f"User ID: {user_context.user_id}")
    print(f"Profile ID: {user_context.profile_id}")
    print("Headers:")
    for key, value in headers.items():
        print(f"  {key}: {value}")
```

#### 2. Response analyzer

```python
def analyze_auth_response(response: Response):
    """Phân tích response để debug authentication issues"""
    print(f"Status Code: {response.status_code}")
    print(f"Headers: {dict(response.headers)}")

    try:
        body = response.json()
        print(f"Response Body: {body}")

        if response.status_code == 403:
            print("🚫 403 Forbidden - User không có quyền hoặc headers không đúng")
        elif response.status_code == 401:
            print("🔐 401 Unauthorized - Token không hợp lệ hoặc hết hạn")
        elif response.status_code == 400:
            print("❌ 400 Bad Request - Headers bị thiếu hoặc không đúng format")

    except Exception as e:
        print(f"Response Text: {response.text}")
        print(f"Parse Error: {e}")
```

### Best Practices

#### 1. Sử dụng fixtures cho authenticated clients

```python
# Tốt - Sử dụng fixtures
@pytest.fixture
async def auth_client_admin(client):
    return TestAuthUtils.create_authenticated_client(client, "admin")

async def test_admin_endpoint(auth_client_admin):
    response = await auth_client_admin.get("/admin/users")
    assert response.status_code == 200

# Tránh - Tạo client trong mỗi test
async def test_admin_endpoint_bad(client):
    auth_client = TestAuthUtils.create_authenticated_client(client, "admin")  # Lặp lại
    response = await auth_client.get("/admin/users")
    assert response.status_code == 200
```

#### 2. Test cả positive và negative cases

```python
class TestEndpointPermissions:
    async def test_authorized_access(self, auth_client_admin):
        """Test case tích cực - user có quyền"""
        response = await auth_client_admin.get("/admin/endpoint")
        assert response.status_code == 200

    async def test_unauthorized_access(self, auth_client_user):
        """Test case tiêu cực - user không có quyền"""
        response = await auth_client_user.get("/admin/endpoint")
        assert response.status_code == 403

    async def test_no_auth_access(self, client):
        """Test case tiêu cực - không có authentication"""
        response = await client.get("/admin/endpoint")
        assert response.status_code == 401
```

#### 3. Sử dụng assertion helpers

```python
# Tốt - Sử dụng assertion helpers
async def test_endpoint_access(auth_client):
    response = await auth_client.get("/protected-endpoint")
    AuthTestAssertions.assert_success(response)

# Tránh - Manual assertions
async def test_endpoint_access_manual(auth_client):
    response = await auth_client.get("/protected-endpoint")
    assert response.status_code == 200
    assert response.json()["code"] == "SUCCESS"  # Có thể không consistent
```

#### 4. Cleanup sau tests

```python
class TestWithCleanup:
    async def test_with_dependency_override_removal(self, client):
        """Test với cleanup dependency overrides"""
        try:
            # Remove overrides để test real authentication
            original_overrides = app.dependency_overrides.copy()
            app.dependency_overrides.clear()

            # Thực hiện test
            auth_client = TestAuthUtils.create_authenticated_client(client, "le")
            response = await auth_client.get("/protected-endpoint")
            assert response.status_code == 200

        finally:
            # Restore overrides
            app.dependency_overrides.update(original_overrides)
```

## Kết luận

Authentication Testing Framework cung cấp một cách tiếp cận có cấu trúc và nhất quán để test các API endpoints có yêu cầu authentication. Bằng cách sử dụng các utilities và patterns được cung cấp, developers có thể:

- Test trực tiếp authentication logic mà không cần bypass middleware
- Tạo test cases cho các scenarios authentication khác nhau
- Debug và troubleshoot authentication issues hiệu quả
- Maintain consistency across test suite

Framework này đặc biệt hữu ích cho việc test các endpoints phức tạp như file upload với authentication requirements, và đảm bảo rằng permission logic hoạt động chính xác trong môi trường production.
