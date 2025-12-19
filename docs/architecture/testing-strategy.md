# Testing Strategy

## 🏛 Architecture Alignment

* All debugging and fixes must strictly follow the **Architecture Documentation Index** (`/docs/architecture/index.md`).
* Respect the project's:

  * **Technology Stack** → never use libraries outside `tech-stack.md`.
  * **Unified Project Structure** → place new files/modules correctly.
  * **Coding Standards** → apply style rules from `coding-standards.md`.
  * **Testing Strategy** → ensure new/updated tests follow `testing-strategy.md`.
* For backend changes:

  * Keep `data-models.md` and `database-schema.md` in sync when models or schema evolve.
  * Keep `rest-api-spec.md` updated when endpoints are added/changed.
  * Ensure service integrations match `external-apis.md`.
* If a test/debug fix would violate architecture docs → stop and ask for confirmation instead of applying.

---

## 🧪 Test execution process

1. I will provide the **test command** (file path, specific test, multiple files, or entire suite).
2. If the test suite is large → split into smaller groups or single tests.
3. If a file has many tests → only re-run failing tests or failing groups, not the entire file after every fix.
4. After all failing tests in that file are fixed → re-run the **entire file** to confirm all pass.
5. Repeat until the full suite is green.

---

## 🐞 Debugging rules

⚠️ When running the test, absolutely do **not** use the `-s` flag

```bash
poetry run pytest tests/api/test_collaborator.py::TestCollaborator::test_get_collaborator_followers[1-200-True] 
```

### Error handling

from cores.logger.logging.py import ApiLogger

* **422 / 404 errors or you want view value of data**:

  * Inspect the API or function return values.

  * Debug deeper if needed with:

    ```python
    ApiLogger.debug(value)
    ```

  * View logs:

    ```bash
    tail -n 30 log/debug.log
    ```

* If the error is due to foreign keys or missing data needed for testing, you must use db to seed the data accordingly.

---

## 🔄 Iteration cycle

1. Run requested tests.
2. Debug and fix failing tests.
3. Re-run only failing tests until they pass.
4. Confirm by re-running the entire file.
5. Move to the next file/group until all are green.

---

## 🔑 Database setup (MySQL param)

* Tests are **parametrized to run on MySQL**:

```python
@pytest.mark.parametrize(
    'client,db_session',
    [('mysql', 'mysql')],
    indirect=True
)
```

* This ensures:

  * `client` = AsyncClient bound to MySQL app instance.
  * `db_session` = AsyncSession connected to MySQL engine.
---

## 🛠 JSON Field Handling in MySQL

* Some models (e.g. `Profile.dep_pos`) use **JSON columns**.
* **Insert**: use Python dict/list, SQLAlchemy auto-converts.
* **Select**: MySQL JSON → Python dict/list.
* **Filter**: use `func.json_extract`.

Example:

```python
from sqlalchemy import select, func
from app.modules.profile.domain.models import Profile

stmt = select(Profile).where(
    func.json_extract(Profile.dep_pos, "$[*].position.identifier") == "BTT"
)
result = await db_session.execute(stmt)
profiles = result.scalars().all()
```

⚠️ Always ensure JSON is valid:

✅ `'[{"position": {"identifier": "BTT"}}]'`
❌ `'{id:1}'`

---

## 🔑 E2E Test (Simulated Authentication)

* **Fixtures**:

  * `client_with_user` → overrides auth middleware.
  * Can change requester dynamically via headers.

* Template:

```python
async def dynamic_check_permission_override(req: Request):
    user_id = int(req.headers.get("user-id", "1"))
    req.state.requester = CheckPermissionResult(
        can_action=True, user_id=user_id
    )

main_app.dependency_overrides[check_permission_middleware] = dynamic_check_permission_override
```

* Usage example:

```python
client_with_user.headers["user-id"] = "242"  # ERP UID for user Le
response = await client_with_user.patch("/api/endpoint", json=data)
```

⚠️ Always confirm correct header format via `/app/utils/test_util.py`.

---

## 🛠 Legacy migration

* Old style:

```python
client.curl_api("post", "collaborative-field/", data)
```

* Convert to:

```python
client.post("collaborative-field/", json=data)
```

* For DELETE with body:

```python
client.request("DELETE", "/endpoint", json=data)
```

---

## 🚫 Strict rules

* Never modify API logic, inputs, outputs, requests, or responses.
* Never fake/misuse mocks just to pass tests.
* If debugging cycles repeat and you cannot resolve → stop and ask me.

---

## ✅ Example test commands

```bash
poetry run pytest tests/api/test_collaborator.py::TestCollaborator::test_create_collaborator -v
poetry run pytest tests/api/test_collaborator.py::TestCollaborator -v
tests/api/test_collaborator.py::TestCollaborator::test_create_collaborator -v
tests/api/test_collaborator.py tests/api/test_department.py
```
## 🧹 Debug Logger Cleanup

* **Principle:**

  * After fixing a bug and confirming tests pass, **remove all `ApiLogger.debug(...)` statements** that were added for debugging.
  * Do **not** leave temporary debug loggers in production code or commit them.
  * Keep debug loggers only during **active debugging**.

* **How to check and remove:**
```bash
# Find remaining debug statements
grep "ApiLogger.debug" -R app/ tests/

# Delete manually or via your editor
# e.g., in VSCode, select and remove all lines containing ApiLogger.debug
```
