# Design Document

## Overview

Hệ thống authentication testing framework hiện tại có một số vấn đề:

1. **Vấn đề chính**: API endpoint `/collaborator/import2` trả về 403 Forbidden mặc dù sử dụng token của user TRỊNH THỊ LỆ có quyền
2. **Nguyên nhân**: Test framework hiện tại sử dụng dependency override cho `check_permission_middleware` nhưng không xử lý đúng các headers authentication cần thiết
3. **Headers cần thiết**: `service-management-id`, `user-token`, `Authorization`

Framework cần được cải thiện để hỗ trợ testing trực tiếp với authentication headers chính xác.

## Architecture

### Current Authentication Flow

```mermaid
graph TD
    A[API Request] --> B[AuthMiddleware]
    B --> C{Environment Check}
    C -->|test/DISABLE_AUTH| D[Override Check Access]
    C -->|production| E[Full Authentication]
    D --> F[Set Default User ID=1]
    E --> G[Validate Auth Token]
    G --> H[Validate User Token]
    H --> I[Check Permissions]
    I --> J[Set Request State]
```

### Proposed Enhanced Testing Flow

```mermaid
graph TD
    A[Test Request] --> B[Enhanced Test Client]
    B --> C[Authentication Headers Builder]
    C --> D[Set service-management-id]
    C --> E[Set user-token]
    C --> F[Set Authorization Bearer]
    D --> G[Send Request]
    E --> G
    F --> G
    G --> H[Auth Middleware]
    H --> I[Process Headers]
    I --> J[Set Correct User Context]
    J --> K[API Endpoint]
```

## Components and Interfaces

### 1. Enhanced Test Client Builder

```python
class AuthenticatedTestClient:
    """Enhanced test client với authentication headers được cấu hình sẵn"""

    def __init__(self, base_client: AsyncClient, user_context: UserContext):
        self.client = base_client
        self.user_context = user_context

    async def request(self, method: str, url: str, **kwargs) -> Response:
        """Send request với authentication headers"""
        headers = self._build_auth_headers()
        if 'headers' in kwargs:
            headers.update(kwargs['headers'])
        kwargs['headers'] = headers
        return await self.client.request(method, url, **kwargs)
```

### 2. User Context Manager

```python
@dataclass
class UserContext:
    """Context chứa thông tin user cho testing"""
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
            "user-id": str(self.user_id)  # For override middleware
        }
```

### 3. Authentication Headers Builder

```python
class AuthHeadersBuilder:
    """Builder pattern để tạo authentication headers"""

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

### 4. Test Utilities Enhancement

```python
class TestAuthUtils:
    """Utility functions cho authentication testing"""

    @staticmethod
    def create_authenticated_client(
        base_client: AsyncClient,
        user_name: str
    ) -> AuthenticatedTestClient:
        """Tạo authenticated client cho user cụ thể"""
        user_context = TestAuthUtils.get_user_context(user_name)
        return AuthenticatedTestClient(base_client, user_context)

    @staticmethod
    def get_user_context(user_name: str) -> UserContext:
        """Lấy user context từ test data"""
        # Implementation sử dụng existing UserToken, UserIdEnum, ProfileIdEnum
        pass
```

## Data Models

### Enhanced User Test Data

```python
@dataclass
class TestUser:
    """Enhanced test user data model"""
    name: str
    user_id: int
    profile_id: int
    full_name: str
    token: str
    permissions: List[str]
    departments: List[Dict]
    positions: List[Dict]

    def has_permission(self, permission: str) -> bool:
        """Check if user has specific permission"""
        return permission in self.permissions
```

### Authentication Test Scenarios

```python
class AuthTestScenario:
    """Test scenarios cho authentication"""

    VALID_USER_WITH_PERMISSION = "valid_user_with_permission"
    VALID_USER_WITHOUT_PERMISSION = "valid_user_without_permission"
    INVALID_TOKEN = "invalid_token"
    EXPIRED_TOKEN = "expired_token"
    MISSING_HEADERS = "missing_headers"
```

## Error Handling

### Authentication Error Types

1. **401 Unauthorized**: Token không hợp lệ hoặc hết hạn
2. **403 Forbidden**: User không có quyền truy cập
3. **400 Bad Request**: Missing required headers

### Error Response Format

```python
{
    "code": "UNAUTHORIZED" | "FORBIDDEN" | "BAD_REQUEST",
    "message": "Detailed error message",
    "data": null
}
```

### Enhanced Error Handling in Tests

```python
class AuthTestAssertions:
    """Assertion helpers cho authentication testing"""

    @staticmethod
    def assert_unauthorized(response: Response):
        """Assert response is 401 Unauthorized"""
        assert response.status_code == 401
        assert response.json()["code"] == "UNAUTHORIZED"

    @staticmethod
    def assert_forbidden(response: Response):
        """Assert response is 403 Forbidden"""
        assert response.status_code == 403
        assert response.json()["code"] == "FORBIDDEN"
```

## Testing Strategy

### 1. Unit Tests

- Test individual components (AuthHeadersBuilder, UserContext)
- Test authentication utilities
- Mock external dependencies

### 2. Integration Tests

- Test authentication flow end-to-end
- Test với real authentication middleware
- Test với different user contexts

### 3. API Tests

- Test endpoints với authenticated clients
- Test permission scenarios
- Test error cases

### Test Structure

```python
class TestAuthenticationFramework:
    """Test suite cho authentication framework"""

    async def test_create_authenticated_client(self):
        """Test tạo authenticated client"""
        pass

    async def test_user_with_permission_can_access(self):
        """Test user có quyền có thể truy cập"""
        pass

    async def test_user_without_permission_gets_403(self):
        """Test user không có quyền nhận 403"""
        pass

    async def test_invalid_token_gets_401(self):
        """Test token không hợp lệ nhận 401"""
        pass
```

### Specific Test for Import2 Endpoint

```python
class TestCollaboratorImport2:
    """Test suite cho endpoint /collaborator/import2"""

    async def test_le_user_can_import(self):
        """Test user TRỊNH THỊ LỆ có thể import"""
        # Setup
        client = TestAuthUtils.create_authenticated_client(base_client, "le")

        # Execute
        response = await client.post(
            "/collaborator/import2?start_row=1&end_row=111",
            files={"file": ("test.xlsx", test_file_content, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")}
        )

        # Assert
        assert response.status_code == 202
```

## Implementation Plan

### Phase 1: Core Components

1. Implement UserContext dataclass
2. Implement AuthHeadersBuilder
3. Implement AuthenticatedTestClient
4. Update existing test utilities

### Phase 2: Integration

1. Integrate với existing test fixtures
2. Update conftest.py với new utilities
3. Ensure backward compatibility

### Phase 3: Testing & Documentation

1. Create comprehensive test suite
2. Update documentation
3. Create usage examples

### Phase 4: Migration

1. Migrate existing tests to use new framework
2. Fix specific import2 endpoint issue
3. Validate all authentication scenarios
