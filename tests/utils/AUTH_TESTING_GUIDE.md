# Authentication Testing Framework - Usage Guide

## Tổng quan

Authentication Testing Framework cung cấp các utilities để test authentication một cách hiệu quả và chính xác. Framework này bao gồm:

1. **AuthTestScenario** - Enum định nghĩa các scenarios khác nhau cho authentication testing
2. **AuthTestAssertions** - Class cung cấp helper methods cho các assertions thường dùng
3. **AuthErrorHandler** - Utility class để xử lý và phân tích authentication errors

## AuthTestScenario

### Các Scenarios Có Sẵn

```python
from tests.utils.auth_testing import AuthTestScenario

# Scenarios chính
AuthTestScenario.VALID_USER_WITH_PERMISSION      # User hợp lệ có quyền
AuthTestScenario.VALID_USER_WITHOUT_PERMISSION   # User hợp lệ không có quyền
AuthTestScenario.INVALID_TOKEN                   # Token không hợp lệ
AuthTestScenario.EXPIRED_TOKEN                   # Token đã hết hạn
AuthTestScenario.MISSING_HEADERS                 # Thiếu tất cả headers
AuthTestScenario.MISSING_SERVICE_ID              # Thiếu service-management-id
AuthTestScenario.MISSING_USER_TOKEN              # Thiếu user-token
AuthTestScenario.MISSING_AUTHORIZATION           # Thiếu Authorization header
AuthTestScenario.INVALID_SERVICE_ID              # Service ID không hợp lệ
AuthTestScenario.MALFORMED_TOKEN                 # Token có format sai
```

### Cách Sử Dụng

```python
from tests.utils.auth_testing import TestAuthUtils, AuthTestScenario

# Tạo headers cho scenario cụ thể
headers = TestAuthUtils.create_scenario_headers(
    AuthTestScenario.INVALID_TOKEN,
    base_user="le"
)

# Tạo authenticated client cho scenario
auth_client = TestAuthUtils.create_scenario_client(
    base_client,
    AuthTestScenario.VALID_USER_WITH_PERMISSION,
    base_user="le"
)

# Lấy expected status code cho scenario
expected_status = TestAuthUtils.get_expected_status_for_scenario(
    AuthTestScenario.INVALID_TOKEN
)  # Returns 401
```

## AuthTestAssertions

### Assertion Methods

```python
from tests.utils.auth_testing import AuthTestAssertions

# Assert 401 Unauthorized
AuthTestAssertions.assert_unauthorized(response, "Custom error message")

# Assert 403 Forbidden
AuthTestAssertions.assert_forbidden(response, "User lacks permission")

# Assert 400 Bad Request
AuthTestAssertions.assert_bad_request(response, "Invalid request format")

# Assert success với custom status code
AuthTestAssertions.assert_success(response, 202, "Should return 202 Accepted")

# Assert có authentication error (401 hoặc 403)
AuthTestAssertions.assert_has_auth_error(response)
AuthTestAssertions.assert_has_auth_error(response, "UNAUTHORIZED")

# Assert response chứa message cụ thể
AuthTestAssertions.assert_response_contains_message(response, "Invalid token")

# Assert response chứa user context đúng
AuthTestAssertions.assert_user_context_in_response(response, expected_user_id=242)
```

### Ví Dụ Sử Dụng

```python
@pytest.mark.asyncio
async def test_protected_endpoint_with_invalid_token(self, client):
    """Test endpoint với invalid token"""
    # Tạo client với invalid token
    auth_client = TestAuthUtils.create_scenario_client(
        client, AuthTestScenario.INVALID_TOKEN, "le"
    )

    # Call protected endpoint
    response = await auth_client.get("/protected-endpoint")

    # Assert response
    AuthTestAssertions.assert_unauthorized(response, "Invalid token should return 401")
    AuthTestAssertions.assert_response_contains_message(response, "invalid")
```

## AuthErrorHandler

### Utility Methods

```python
from tests.utils.auth_testing import AuthErrorHandler

# Lấy error type từ response
error_type = AuthErrorHandler.get_error_type(response)  # "UNAUTHORIZED", "FORBIDDEN", etc.

# Lấy error message từ response
error_message = AuthErrorHandler.get_error_message(response)

# Kiểm tra loại error
is_auth_error = AuthErrorHandler.is_auth_error(response)        # 401 hoặc 403
is_permission_error = AuthErrorHandler.is_permission_error(response)  # 403
is_token_error = AuthErrorHandler.is_token_error(response)      # 401

# Tạo error summary đầy đủ
error_summary = AuthErrorHandler.create_error_summary(response)
```

### Error Summary Structure

```python
{
    "status_code": 401,
    "error_type": "UNAUTHORIZED",
    "error_message": "Invalid token",
    "is_auth_error": True,
    "is_permission_error": False,
    "is_token_error": True,
    "response_headers": {"Content-Type": "application/json"},
    "response_text": "Full response text..."
}
```

## Integrated Testing Approach

### Test Multiple Scenarios

```python
@pytest.mark.asyncio
async def test_endpoint_with_multiple_auth_scenarios(self, client):
    """Test endpoint với multiple authentication scenarios"""
    endpoint = "/protected-endpoint"

    scenarios_to_test = [
        (AuthTestScenario.VALID_USER_WITH_PERMISSION, 200),
        (AuthTestScenario.VALID_USER_WITHOUT_PERMISSION, 403),
        (AuthTestScenario.INVALID_TOKEN, 401),
        (AuthTestScenario.EXPIRED_TOKEN, 401),
        (AuthTestScenario.MISSING_HEADERS, 401),
    ]

    for scenario, expected_status in scenarios_to_test:
        # Tạo client cho scenario
        auth_client = TestAuthUtils.create_scenario_client(client, scenario, "le")

        # Call endpoint
        response = await auth_client.get(endpoint)

        # Assert response theo scenario
        TestAuthUtils.assert_scenario_response(response, scenario)

        # Additional custom assertions
        assert response.status_code == expected_status

        # Log error details nếu cần
        if AuthErrorHandler.is_auth_error(response):
            error_summary = AuthErrorHandler.create_error_summary(response)
            print(f"Scenario {scenario.value}: {error_summary['error_type']}")
```

### Test Specific Import2 Endpoint Issue

```python
@pytest.mark.asyncio
async def test_collaborator_import2_authentication(self, client):
    """Test /collaborator/import2 endpoint với proper authentication"""

    # Test với user TRỊNH THỊ LỆ (le) có quyền
    auth_client = TestAuthUtils.create_scenario_client(
        client, AuthTestScenario.VALID_USER_WITH_PERMISSION, "le"
    )

    # Prepare test file
    test_file_content = b"test,data\n1,2"
    files = {
        "file": ("test.xlsx", test_file_content,
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    }

    # Call import endpoint
    response = await auth_client.post(
        "/collaborator/import2?start_row=1&end_row=2",
        files=files
    )

    # Assert success (có thể là 200 hoặc 202)
    if response.status_code in [200, 202]:
        AuthTestAssertions.assert_success(response, response.status_code)
    else:
        # Debug error nếu không thành công
        error_summary = AuthErrorHandler.create_error_summary(response)
        pytest.fail(f"Import failed: {error_summary}")

    # Test với user không có quyền
    auth_client_no_permission = TestAuthUtils.create_scenario_client(
        client, AuthTestScenario.VALID_USER_WITHOUT_PERMISSION, "le"
    )

    response = await auth_client_no_permission.post(
        "/collaborator/import2?start_row=1&end_row=2",
        files=files
    )

    # Should return 403 Forbidden
    AuthTestAssertions.assert_forbidden(response, "User without permission should get 403")
```

## Best Practices

### 1. Sử Dụng Scenarios Thay Vì Manual Headers

```python
# ❌ Không nên - manual header construction
headers = {
    "service-management-id": "collaborator-service",
    "user-token": "invalid_token",
    "Authorization": "Bearer invalid"
}

# ✅ Nên - sử dụng scenarios
headers = TestAuthUtils.create_scenario_headers(AuthTestScenario.INVALID_TOKEN, "le")
```

### 2. Sử Dụng Specific Assertions

```python
# ❌ Không nên - generic assertion
assert response.status_code == 401

# ✅ Nên - specific assertion với message
AuthTestAssertions.assert_unauthorized(response, "Invalid token should return 401")
```

### 3. Log Error Details Cho Debugging

```python
if not response.status_code == 200:
    error_summary = AuthErrorHandler.create_error_summary(response)
    print(f"Request failed: {error_summary}")
```

### 4. Test Comprehensive Scenarios

```python
# Test tất cả scenarios quan trọng cho mỗi protected endpoint
important_scenarios = [
    AuthTestScenario.VALID_USER_WITH_PERMISSION,
    AuthTestScenario.VALID_USER_WITHOUT_PERMISSION,
    AuthTestScenario.INVALID_TOKEN,
    AuthTestScenario.MISSING_HEADERS,
]

for scenario in important_scenarios:
    # Test logic here
    pass
```

## Troubleshooting

### Common Issues

1. **SQLAlchemy Model Dependencies**: Nếu gặp lỗi SQLAlchemy khi import, hãy đảm bảo database được setup đúng trong test fixtures.

2. **Token Expiration**: Expired tokens được tạo với timestamp cũ. Nếu cần test với real expired tokens, có thể modify `create_scenario_headers`.

3. **Service ID Validation**: Một số endpoints có thể require specific service IDs. Có thể customize bằng `with_service_id()` method.

### Debug Tips

```python
# Log tất cả headers được gửi
headers = TestAuthUtils.create_scenario_headers(scenario, "le")
print(f"Headers: {headers}")

# Log error summary cho failed requests
if response.status_code >= 400:
    error_summary = AuthErrorHandler.create_error_summary(response)
    print(f"Error: {error_summary}")

# Validate user context trước khi sử dụng
user_context = TestAuthUtils.create_user_context("le")
is_valid = TestAuthUtils.validate_user_context(user_context)
print(f"User context valid: {is_valid}")
```

## Migration từ Old Testing Approach

### Before (Old Approach)

```python
# Manual header construction
headers = {
    "service-management-id": "collaborator-service",
    "user-token": UserToken.LE.value,
    "Authorization": f"Bearer {some_token}",
    "user-id": "242"
}

response = await client.get("/endpoint", headers=headers)
assert response.status_code == 200
```

### After (New Approach)

```python
# Sử dụng authentication testing framework
auth_client = TestAuthUtils.create_scenario_client(
    client, AuthTestScenario.VALID_USER_WITH_PERMISSION, "le"
)

response = await auth_client.get("/endpoint")
AuthTestAssertions.assert_success(response, 200, "Endpoint should return success")
```

Framework này giúp tests trở nên consistent, maintainable và dễ debug hơn!
