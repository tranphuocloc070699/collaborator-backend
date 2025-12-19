# Authentication Fixtures Guide

Hướng dẫn sử dụng các authentication fixtures mới trong testing framework.

## Tổng quan

Authentication fixtures cung cấp các test clients đã được cấu hình sẵn authentication headers để test các API endpoints một cách chính xác và hiệu quả.

## Các Fixtures có sẵn

### 1. `authenticated_client`

Fixture chính cung cấp AuthenticatedTestClient cho user 'le' (TRỊNH THỊ LỆ).

```python
async def test_api_endpoint(authenticated_client):
    response = await authenticated_client.get("/some-endpoint")
    assert response.status_code == 200
```

**Đặc điểm:**

- User mặc định: 'le' (TRỊNH THỊ LỆ, user_id=242)
- Tự động set authentication headers
- Hỗ trợ tất cả HTTP methods (GET, POST, PUT, DELETE, PATCH)
- Có thể switch user trong test

### 2. `auth_client_le`

Shortcut fixture cho user 'le'.

```python
async def test_le_user_access(auth_client_le):
    response = await auth_client_le.post("/collaborator/import2")
    assert response.status_code == 202
```

### 3. `auth_client_loi`

Authenticated client cho user 'loi' (NGUYỄN VĂN LỢI).

```python
async def test_loi_user_access(auth_client_loi):
    response = await auth_client_loi.get("/profile")
    assert response.status_code == 200
```

### 4. `auth_client_do`

Authenticated client cho user 'do' (PHAN NGHỆ ĐÔ).

```python
async def test_do_user_access(auth_client_do):
    response = await auth_client_do.get("/admin/dashboard")
    assert response.status_code == 200
```

### 5. `auth_client_factory`

Factory fixture để tạo authenticated client cho bất kỳ user nào.

```python
async def test_multiple_users(auth_client_factory):
    # Tạo client cho user 'le'
    client_le = await auth_client_factory("le")
    response_le = await client_le.get("/profile")

    # Tạo client cho user 'minhtrung'
    client_mt = await auth_client_factory("minhtrung")
    response_mt = await client_mt.get("/profile")

    assert response_le.status_code == 200
    assert response_mt.status_code == 200
```

## Backward Compatibility

Các fixtures cũ vẫn hoạt động bình thường:

```python
# Vẫn hoạt động như trước
async def test_old_style(client_with_user):
    response = await client_with_user.get("/endpoint")
    assert response.status_code == 200

async def test_old_style_2(client):
    response = await client.get("/endpoint")
    assert response.status_code == 200
```

## Authentication Headers

Các fixtures tự động set các headers sau:

```python
{
    "service-management-id": "collaborator-service",
    "user-token": "<jwt_token_for_user>",
    "Authorization": "Bearer <auth_token>",
    "user-id": "<user_id>",
    "content-type": "application/json; charset=utf-8",
    "accept": "application/json"
}
```

## Advanced Usage

### Switch User trong Test

```python
async def test_switch_user(authenticated_client):
    # Ban đầu là user 'le'
    assert authenticated_client.get_current_user_id() == 242

    # Switch sang user 'loi'
    from tests.utils.auth_testing import TestAuthUtils
    new_context = TestAuthUtils.create_user_context("loi")
    authenticated_client.switch_user(new_context)

    # Bây giờ là user 'loi'
    assert authenticated_client.get_current_user_id() == 377
```

### Custom Headers

```python
async def test_custom_headers(authenticated_client):
    response = await authenticated_client.get(
        "/endpoint",
        headers={"Custom-Header": "custom-value"}
    )
    # Authentication headers vẫn được tự động thêm
    assert response.status_code == 200
```

### Test Authentication Scenarios

```python
from tests.utils.auth_testing import AuthTestScenario, TestAuthUtils

async def test_auth_scenarios(auth_client_factory):
    # Test user có quyền
    client = await auth_client_factory("le")
    response = await client.get("/protected-endpoint")
    assert response.status_code == 200

    # Test user không có quyền
    client = await auth_client_factory("do")  # User có ít quyền hơn
    response = await client.get("/admin-only-endpoint")
    assert response.status_code == 403
```

## Available Users

Các users có sẵn cho testing:

| User Name | Full Name       | User ID | Profile ID | Permissions       |
| --------- | --------------- | ------- | ---------- | ----------------- |
| le        | TRỊNH THỊ LỆ    | 242     | 50         | Phó Trưởng ban    |
| loi       | NGUYỄN VĂN LỢI  | 377     | 361        | Tổ trưởng         |
| do        | PHAN NGHỆ ĐÔ    | 259     | 36         | Trưởng ban        |
| minhtrung | ĐINH MINH TRUNG | 4       | 6          | Phó Tổng Biên tập |
| toan      | TRẦN XUÂN TOÀN  | 7       | 7          | Phó Tổng Biên tập |

## Best Practices

### 1. Sử dụng Fixture phù hợp

```python
# Tốt: Sử dụng fixture cụ thể cho user cố định
async def test_le_specific_feature(auth_client_le):
    pass

# Tốt: Sử dụng factory cho multiple users
async def test_multiple_users(auth_client_factory):
    pass

# Tránh: Sử dụng authenticated_client rồi switch user không cần thiết
```

### 2. Test Permission Scenarios

```python
async def test_permission_scenarios(auth_client_factory):
    # Test user có quyền cao
    admin_client = await auth_client_factory("do")  # Trưởng ban
    response = await admin_client.delete("/admin/delete-something")
    assert response.status_code == 200

    # Test user có quyền thấp
    user_client = await auth_client_factory("toan")
    response = await user_client.delete("/admin/delete-something")
    assert response.status_code == 403
```

### 3. Combine với Assertions

```python
from tests.utils.auth_testing import AuthTestAssertions

async def test_with_assertions(authenticated_client):
    response = await authenticated_client.get("/protected")

    # Sử dụng assertion helpers
    AuthTestAssertions.assert_success(response)
    AuthTestAssertions.assert_user_context_in_response(response, 242)
```

## Troubleshooting

### 1. Import Errors

Nếu gặp import errors, đảm bảo:

```python
# Đúng
from tests.utils.auth_testing import TestAuthUtils, AuthTestAssertions

# Sai - không import trực tiếp từ conftest
from tests.conftest import authenticated_client  # ❌
```

### 2. Authentication Failures

Nếu test bị 401/403 không mong đợi:

```python
async def test_debug_auth(authenticated_client):
    # Debug headers
    headers = authenticated_client.user_context.get_auth_headers()
    print("Auth headers:", headers)

    # Debug user context
    print("User ID:", authenticated_client.get_current_user_id())
    print("User name:", authenticated_client.user_context.full_name)
```

### 3. Fixture Conflicts

Nếu có conflicts giữa fixtures cũ và mới:

```python
# Sử dụng fixture cụ thể thay vì generic
async def test_specific(auth_client_le):  # ✅
    pass

async def test_generic(client):  # ⚠️ Có thể conflict
    pass
```

## Migration từ Old Fixtures

### Before (Old Style)

```python
async def test_old_style(client_with_user):
    # Phải manually set headers hoặc dựa vào dependency override
    response = await client_with_user.get("/endpoint")
    assert response.status_code == 200
```

### After (New Style)

```python
async def test_new_style(authenticated_client):
    # Headers tự động được set, authentication chính xác hơn
    response = await authenticated_client.get("/endpoint")
    assert response.status_code == 200
```

## Examples

Xem thêm examples trong:

- `tests/test_auth_fixtures.py` - Basic fixture usage
- `tests/test_auth_framework.py` - Advanced authentication testing
- `tests/test_auth_integration_demo.py` - Integration examples
