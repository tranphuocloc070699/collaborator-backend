---
trigger: manual
---

---
type: "manual"
---

## Debug Workflow

### 1. Error Analysis
1. **Run Specific Tests**: `poetry run pytest <test_path>`
2. **Analyze Error Messages**: Identify layer (API/Service/Repository/Database) and error type
3. **Work Backwards**: Trace from error message to root cause

### 2. Common Error Patterns

#### 2.1 SQLAlchemy MissingGreenlet Errors
**Cause**: Accessing lazy-loaded relationships after session commit
**Solution**: Use eager loading with `selectinload()` before commit
```python
# ✅ Correct approach
from sqlalchemy.orm import selectinload
news = await session.get(News, news_id, options=[selectinload(News.marking_status)])
await session.commit()
```

#### 2.2 Permission Issues
**Symptoms**: HTTP 403 errors
**Debug**: Check user ID flow from headers → middleware → service → repository
**Common Issues**: Account ID vs ERP UID mismatch, association table setup

### 3. Strategic Debug Logging

2.  **Kiểm Tra Response API Trực Tiếp Trong Test (Ưu tiên)**:
    - Khi một test case thất bại với lỗi `assert response.status_code == HTTPStatus.OK` (hoặc bất kỳ `HTTPStatus` nào khác), hãy thêm dòng `ApiLogger.debug(response.json())` hoặc `ApiLogger.debug(response.text)` ngay trước dòng `assert` đó.
    - Điều này giúp bạn xem trực tiếp nội dung response từ API, đặc biệt hữu ích để phát hiện lỗi validation từ Pydantic (lỗi 422) hoặc các lỗi server (lỗi 500) với thông tin chi tiết.
    - **Ví dụ**:
      ```python
      response = await client.post(NEWS_API_URL, json=payload)
      ApiLogger.debug(response.json()) # Hoặc response.text nếu không phải JSON
      assert response.status_code == HTTPStatus.OK
      ```

3.  **Sử Dụng Logger Để Kiểm Tra Biến/Luồng Thực Thi**:
    - Để kiểm tra giá trị của biến hoặc luồng thực thi trong service/repository, hãy sử dụng `ApiLogger.debug(value)`.
    - **Đặt debug logging tại các điểm quyết định quan trọng**:
      - Đầu vào của service methods
      - Trước và sau các database queries
      - Tại các điểm validation/permission check
      - Khi chuyển đổi dữ liệu giữa các layers
    - **Lưu ý**: Luôn nhớ xóa các dòng `ApiLogger.debug` sau khi đã debug xong để giữ cho code sạch sẽ và tránh làm đầy log trong môi trường production.

### 4. Systematic Debugging Workflow

#### 4.1 Trace Data Flow Between Layers
```python
# API Layer
ApiLogger.debug(f"API received payload: {payload}")
ApiLogger.debug(f"Headers: {dict(request.headers)}")

# Service Layer
ApiLogger.debug(f"Service method called with: {input_params}")
ApiLogger.debug(f"User context: {marker_id}")

# Repository Layer
ApiLogger.debug(f"Repository query params: {query_params}")
ApiLogger.debug(f"Query result: {result}")
```

#### 4.2 Test Hypotheses Incrementally
- Thay đổi một thứ tại một thời điểm
- Chạy test sau mỗi thay đổi để xác nhận hypothesis
- Không thực hiện nhiều thay đổi cùng lúc

#### 4.3 Verify Relationships and Associations
```python
# Debug association tables
from app.modules.marking_flow.domain.models import MarkingFlowMarker
markers_in_flow = await db_session.scalars(
    select(MarkingFlowMarker).where(MarkingFlowMarker.marking_flow_id == flow_id)
)
ApiLogger.debug(f"Markers in flow: {[m.account_id for m in markers_in_flow]}")
```

### 5. Advanced Debugging Techniques

#### 5.1 Multi-User Workflow Testing
```python
# Dynamic authentication override for multi-user tests
async def dynamic_check_permission_override(req: Request):
    user_id = int(req.headers.get("user-id", "1"))
    req.state.requester = CheckPermissionResult(can_action=True, user_id=user_id)

# Override middleware
from app.main import app as main_app
main_app.dependency_overrides[check_permission_middleware] = dynamic_check_permission_override

# Switch users in test
client.headers["user-id"] = str(user_level1.id)  # Level 1 user
client.headers["user-id"] = str(user_level2.id)  # Level 2 user
```

#### 5.2 Database State Verification
```python
# Verify database state at key points
news_after_import = await session.get(News, news_id, options=[selectinload(News.marking_status)])
ApiLogger.debug(f"News marking level: {news_after_import.current_marking_level}")
```

### 6. Enterprise-Scale Data Processing Debugging

#### 6.1 Large Dataset Import Debugging (12K+ Rows)
**Common Issues:**
- Memory overflow, constraint violations, session rollback failures, performance degradation

**Debug Strategies:**
```python
# Memory monitoring
import psutil
memory_mb = psutil.Process().memory_info().rss / 1024 / 1024
ApiLogger.debug(f"Memory usage: {memory_mb:.1f}MB")

# Batch processing verification
ApiLogger.debug(f"Processing batch {batch_num}: rows {start_row}-{end_row}")

# Constraint violation handling
try:
    await session.flush()
except IntegrityError as e:
    ApiLogger.error(f"Constraint violation in row {row_num}: {str(e)}")
    await session.rollback()
```

#### 6.2 Production Data Quality Issues
**Duplicate Handling:**
```python
# Bank number duplicate detection
existing_contributor = await session.scalar(
    select(Contributor).where(Contributor.bank_number == bank_number).limit(1)
)
if existing_contributor:
    bank_number = f"{bank_number}_{account.id}"  # Make unique
    ApiLogger.warning(f"Duplicate bank number, using: {bank_number}")
```

**Performance Optimization:**
```python
# Batch size optimization
batch_sizes = [100, 250, 500]
for batch_size in batch_sizes:
    start_time = time.time()
    # ... process batch
    processing_time = time.time() - start_time
    rows_per_second = batch_size / processing_time
    ApiLogger.info(f"Batch {batch_size}: {rows_per_second:.1f} rows/sec")
```

### 7. Test Data Management Debugging

#### 7.1 Scenario Builder Debugging
- **Field Name Consistency**: Use CamelCase for API responses (scenarioType, totalCount, createdEntities)
- **Enum Synchronization**: Ensure ScenarioTypeEnum matches factory builders and configs exactly
- **Dependency Resolution**: Verify scenario dependencies are properly configured and available
- **Environment Variables**: Use `@patch.dict(os.environ, {"ENVIRONMENT": "development"})` for testing

#### 7.2 API Response Debugging
```python
# Always debug API responses first
ApiLogger.debug(f"Response status: {response.status_code}")
ApiLogger.debug(f"Response body: {response.text}")
assert response.status_code == HTTPStatus.OK
```

#### 7.3 Database State Verification
```python
# Verify foundation data preservation
result = await db_session.execute(text("SELECT COUNT(*) FROM accounts WHERE erp_uid < 1000"))
foundation_count = result.scalar()
assert foundation_count > 0  # Foundation data preserved

# Verify test data cleanup
result = await db_session.execute(text("SELECT COUNT(*) FROM accounts WHERE erp_uid >= 1000"))
test_count = result.scalar()
assert test_count == 0  # Test data cleared
```

### 8. Best Practices

- **Test Environment**: Check `tests/conftest.py` for fixture definitions
- **Cleanup**: Always remove debug logging after fixing issues
- **Incremental Testing**: Test one change at a time
- **Hypothesis Testing**: Form specific hypotheses and test them systematically



