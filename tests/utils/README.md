# Authentication Testing Framework

Framework hỗ trợ testing authentication một cách hiệu quả và chính xác cho hệ thống collaborator.

## Tổng quan

Authentication Testing Framework cung cấp các utilities để:

- Tạo test clients với authentication headers đã được cấu hình sẵn
- Tạo authentication headers cho các user khác nhau
- Hỗ trợ switch giữa các users trong test
- Builder pattern để tạo custom headers linh hoạt

## Components chính

### 1. UserContext

Dataclass chứa thông tin user cho testing authentication:

```python
from tests.utils.auth_testing import UserContext

user_context = UserContext(
    user_id=242,
    profile_id=50,
    full_name="TRỊNH THỊ LỆ",
    token="user_token",
    service_id="collaborator-service"
)

# Tạo authentication headers
headers = user_context.get_auth_headers()
```

### 2. AuthHeadersBuilder

Builder pattern để tạo authentication headers linh hoạt:

```python
from tests.utils.auth_testing import AuthHeadersBuilder, TestAuthUtils

user_context = TestAuthUtils.create_user_context("le")

headers = (AuthHeadersBuilder()
          .with_user(user_context)
          .with_service_id("custom-service")
          .with_custom_header("X-Test-Mode", "integration")
          .build())
```

### 3. AuthenticatedTestClient

Enhanced test client với authentication headers được cấu hình sẵn:

```python
from tests.utils.auth_testing import TestAuthUtils

# Tạo authenticated client
auth_client = TestAuthUtils.create_authenticated_client(base_client, "le")

# Sử dụng như AsyncClient bình thường
response = await auth_client.get("/api/endpoint")
response = await auth_client.post("/api/endpoint", json=data)

# Switch user
auth_client.switch_user(TestAuthUtils.create_user_context("loi"))
```

### 4. TestAuthUtils

Utility functions cho authentication testing:

```python
from tests.utils.auth_testing import TestAuthUtils

# Tạo user context
user_context = TestAuthUtils.create_user_context("le")

# Tạo authenticated client
auth_client = TestAuthUtils.create_authenticated_client(client, "le")

# Tạo headers cho user
headers = TestAuthUtils.create_headers_for_user("le")

# Tạo custom headers builder
builder = TestAuthUtils.build_custom_headers()
```

## Cách sử dụng

### Basic Usage

```python
import pytest
from httpx import AsyncClient
from tests.utils.auth_testing import TestAuthUtils

@pytest.mark.asyncio
async def test_api_with_authentication(client: AsyncClient):
    # Tạo authenticated client cho user LE
    auth_client = TestAuthUtils.create_authenticated_client(client, "le")

    # Gọi API với authentication
    response = await auth_client.post("/collaborator/import2", files=files)

    assert response.status_code == 202
```

### Advanced Usage với Custom Headers

```python
@pytest.mark.asyncio
async def test_api_with_custom_headers(client: AsyncClient):
    # Tạo custom headers
    user_context = TestAuthUtils.create_user_context("le")
    headers = (TestAuthUtils.build_custom_headers()
              .with_user(user_context)
              .with_service_id("test-service")
              .with_custom_header("X-Test-Case", "import-test")
              .build())

    # Sử dụng với client thông thường
    response = await client.post("/api/endpoint", headers=headers, json=data)
```

### Switch Users trong Test

```python
@pytest.mark.asyncio
async def test_different_users(client: AsyncClient):
    auth_client = TestAuthUtils.create_authenticated_client(client, "le")

    # Test với user LE
    response1 = await auth_client.get("/api/endpoint")
    assert response1.status_code == 200

    # Switch sang user LOI
    auth_client.switch_user(TestAuthUtils.create_user_context("loi"))

    # Test với user LOI
    response2 = await auth_client.get("/api/endpoint")
    assert response2.status_code == 200
```

## Available Test Users

Framework hỗ trợ các test users sau:

- `"le"`: TRỊNH THỊ LỆ (user_id: 242, profile_id: 50)
- `"loi"`: NGUYỄN VĂN LỢI (user_id: 377, profile_id: 361)
- `"do"`: PHAN NGHỆ ĐÔ (user_id: 259, profile_id: 36)
- `"minhtrung"`: ĐINH MINH TRUNG (user_id: 4, profile_id: 6)
- `"toan"`: TRẦN XUÂN TOÀN (user_id: 7, profile_id: 7)

```python
from app.utils.test_util import get_available_test_users

available_users = get_available_test_users()
print(available_users)  # ['le', 'loi', 'do', 'minhtrung', 'toan']
```

## Integration với Existing Tests

Framework được thiết kế để tương thích với existing test infrastructure:

```python
@pytest.mark.asyncio
async def test_existing_compatibility(client_with_user: AsyncClient):
    # Có thể sử dụng cùng với existing fixtures
    auth_client = TestAuthUtils.create_authenticated_client(client_with_user, "le")

    # Hoặc tạo headers thủ công
    headers = TestAuthUtils.create_headers_for_user("le")
    response = await client_with_user.get("/api/endpoint", headers=headers)
```

## Authentication Headers

Framework tự động tạo các headers cần thiết:

- `service-management-id`: Service ID (mặc định: "collaborator-service")
- `user-token`: User token từ UserToken enum
- `Authorization`: Bearer JWT token
- `user-id`: User ID cho override middleware
- `content-type`: "application/json; charset=utf-8"
- `accept`: "application/json"

## Error Handling

```python
# Xử lý user không tồn tại
try:
    user_context = TestAuthUtils.create_user_context("invalid_user")
except KeyError as e:
    print(f"User không tồn tại: {e}")
```

## Best Practices

1. **Sử dụng AuthenticatedTestClient** cho các test cần authentication liên tục
2. **Sử dụng create_headers_for_user()** cho các test cần control headers thủ công
3. **Sử dụng AuthHeadersBuilder** cho các test cases phức tạp cần custom headers
4. **Switch users** thay vì tạo client mới để tối ưu performance
5. **Verify user context** trước khi chạy test để đảm bảo đúng user

## Troubleshooting

### Lỗi 403 Forbidden

- Kiểm tra user có quyền truy cập endpoint không
- Verify authentication headers được set đúng
- Kiểm tra middleware override hoạt động đúng

### Lỗi 401 Unauthorized

- Kiểm tra JWT token được tạo đúng
- Verify Authorization header format
- Kiểm tra token expiration

### User không tồn tại

- Sử dụng `get_available_test_users()` để xem danh sách users
- Kiểm tra spelling của user name
- Verify user data trong test_util.py
