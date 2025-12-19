# Tài liệu Kiến trúc & Best Practices

Dự án brownfield này sử dụng stack:

* **FastAPI** (API layer, DI, OpenAPI)
* **SQLAlchemy async v2** (ORM, async engine/session)
* **Alembic** (migrations SQLAlchemy 2.0)
* **Pydantic v2 + pydantic-settings** (schema validation, cấu hình từ môi trường)

**Mục tiêu**: giúp kỹ sư và AI agent hiểu nhanh kiến trúc, luồng DI, ORM/migration, testing và các thực hành tốt.

---

## 1) Tổng quan kiến trúc & cấu trúc

* **API layer**: `app/main.py`
* **DI & Unit of Work**: `app/infrastructure/unit_of_work.py`
* **ORM & Session**: `cores/component/sqlalchemy.py`
* **Repository pattern**:

  * Base: `cores/repository/mysql_sqlalchemy_repository.py`
  * Domain: `app/modules/*/infrastructure/repository.py`
* **Schemas**: `app/modules/*/application/schemas.py`
* **Settings**: `cores/config/*.py`
* **Migrations**: `migrations/`
* **Testing**: `tests/conftest.py`, `tests/api/*`

⚠️ `cores/` là submodule chung → không chỉnh sửa.

---

## 2) FastAPI (API layer, DI, request/response)

* Đăng ký router, middleware, security dependencies trong `app/main.py`.
* DI qua `Depends`:

  * Auth: `cores/middleware/auth.py`
  * DB session: `cores/component/sqlalchemy.py`
  * UoW: `app/infrastructure/unit_of_work.py`
* Schema dùng Pydantic v2, mapping domain → schema qua helper (`from_domain`).

**Best practices**:

* Đặt dependencies ở router-level khi có yêu cầu chung.
* Luôn khai báo `response_model`.
* Gắn tags để OpenAPI rõ ràng.

---

## 3) SQLAlchemy async v2 (Engine/Session/ORM)

* Tạo engine/session async trong `cores/component/sqlalchemy.py`.
* Base ORM hỗ trợ `from_pydantic` / `to_pydantic`.

**Best practices**:

* Luôn làm việc trong transaction (UoW).
* Không chia sẻ session giữa request.
* Dùng `selectinload`/`joinedload` để tối ưu N+1.

---

## 4) Unit of Work & Repository Pattern

* UoW quản lý transaction và cung cấp repositories.
* Repo xử lý CRUD/filter/sort, không chứa logic nghiệp vụ.

**Best practices**:

* Domain logic để trong service, không để trong repo.
* Commit chỉ trong UoW.
* Filter/sort/paginate tại repo.

---

## 5) Pydantic v2 & pydantic-settings

* Dùng `model_dump` / `model_validate`, khai báo `Field` có ràng buộc.
* Settings gom trong lớp `BaseSettings`, load từ `.env`.
* DSN async cho runtime, DSN sync cho Alembic.

**Best practices**:

* Không truy cập trực tiếp `os.environ`.
* Gom cấu hình vào singleton.

---

## 6) Alembic (Migrations)

Quy trình:

1. Cập nhật model ORM
2. `alembic revision --autogenerate -m "<msg>"`
3. Rà soát file migration
4. `alembic upgrade head`

**Best practices**:

* Không sửa DB thủ công.
* Luôn kiểm tra schema ở môi trường test.

---

## 7) Testing

* Fixtures chính:

  * `db_session` (sqlite/mysql)
  * `client_with_user` (async HTTP client, override dependencies)
  * `stub_external_clients`
* Test dữ liệu qua helper thay vì SQL trực tiếp.

**Best practices**:

* Test hành vi API, không phụ thuộc implementation.
* Rollback/teardown sạch để tránh side effects.

---

## 8) Error Handling, Logging, Observability

* Middleware lỗi: `cores/middleware/error_handler.py`.
* Logging structured, có context (user\_id, request\_id…).
* Không log thông tin nhạy cảm.

---

## 9) OpenAPI

* Dùng tags để nhóm endpoint.
* Thêm mô tả/ràng buộc với `Field`.
* Security scheme phản ánh qua dependencies.

---

## 10) Checklist Nhanh

* [ ] Tạo schemas (In/Update/Out) có ràng buộc rõ ràng.
* [ ] Repo theo domain, kế thừa base repo.
* [ ] Service chứa logic nghiệp vụ, repo chỉ CRUD.
* [ ] Commit trong UoW.
* [ ] Mọi thay đổi schema qua Alembic.
* [ ] Test với fixtures/helpers.
* [ ] Log structured, không log secrets.
* [ ] OpenAPI rõ ràng, có tags/summary.
