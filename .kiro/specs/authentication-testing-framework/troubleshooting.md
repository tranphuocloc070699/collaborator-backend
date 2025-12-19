# Authentication Testing Framework - Troubleshooting Guide

## Mục lục

1. [Vấn đề thường gặp](#vấn-đề-thường-gặp)
2. [Debug utilities](#debug-utilities)
3. [Error codes và meanings](#error-codes-và-meanings)
4. [Best practices để tránh lỗi](#best-practices-để-tránh-lỗi)
5. [FAQ](#faq)

## Vấn đề thường gặp

### 1. 403 Forbidden mặc dù user có quyền

**Triệu chứng:**
```
HTTP 403 Forbidden
{
  "code": "FORBIDDEN",
  "message": "Access denied",
  "data": null
}
```

**Nguyên nhân có thể:**
- Headers authentication không đúng format
- Service ID không khớp với endpoint requirements
- User token không được tạo đúng cách
- Dependency override vẫn đang active và conflict với real auth

**Cách debug:**

```python
# 1. Kiểm tra headers được tạo
def debug_headers(user_name: str):
    user_context = TestAuthUtils.get_user_context(user_name)
    headers = user_context.get_auth_headers()
    
    print("=== Generated Headers ===")
    for key, value in headers.items():
        print(f"{key}: {value}")
    
    # Kiểm tra required headers
    required = ["service-management-id", "user-token", "Authorization", "user-id"]
    missing = [h for h in required if h not in headers or not headers[h]]
    
    if missing:
        print(f"❌ Missing headers: {missing}")
    else:
        print("✅ All required headers present")

# 2. Test headers manually
async def test_manual_headers(client):
    user_context = TestAuthUtils.get_user_context("le")
    headers = user_context.get_auth_headers()
    
    print("Testing with headers:", headers)
    response = await client.get("/api/protected-endpoint", headers=headers)
    print(f"Response: {response.status_code} - {response.text}")

# 3. Kiểm tra dependency overrides
def check_dependency_overrides():
    from app.main import app
    
    if hasattr(app, 'dependency_overrides') and app.dependency_overrides:
        print("⚠️  Active dependency overrides:")
        for dep, override in app.dependency_overrides.items():
            print(f"  {dep.__name__} -> {override.__name__}")
    else:
        print("✅ No dependency overrides active")
```

**Giải pháp:**

```python
# Giải pháp 1: Đảm bảo headers đúng format
async def test_with_correct_headers(client):
    auth_