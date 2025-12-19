
          
# Lộ trình refactor brownfield FastAPI + SQLAlchemy 2.0 + Alembic + Pydantic v2

Dưới đây là tài liệu định hướng refactor cho hệ thống hiện tại (brownfield) theo chuẩn hiện đại, đảm bảo an toàn khi chuyển đổi từng bước và tối ưu bảo trì về lâu dài. Tài liệu này bám sát stack bạn nêu: FastAPI 0.116.x, SQLAlchemy 2.0.x (async), Alembic 1.16.x, Pydantic v2 + Pydantic-Settings 2.x; đồng thời tôn trọng ràng buộc của dự án hiện tại.

Lưu ý quan trọng theo quy tắc dự án:
- Không chỉnh sửa thư mục dùng chung <mcfolder name="cores" path="/var/www/collaborator-be/cores"></mcfolder>.
- Sử dụng Poetry để quản lý dependencies, chạy test qua poetry run.
- Khi viết test phức tạp, ưu tiên sử dụng fixtures, và tận dụng util sẵn có:
  - <mcfile name="test_util.py" path="/var/www/collaborator-be/app/utils/test_util.py"></mcfile> (get_profile_data_mapping, prepare_profile_for_test, …)
  - <mcfolder name="profile module" path="/var/www/collaborator-be/app/modules/profile/"></mcfolder>
- Duy trì encoding UTF-8 cho thông báo lỗi và log.

----------------------------------------
1) Roadmap cấp cao (an toàn – tuần tự – có rollback)

Giai đoạn 0 – Thiết lập baseline và guardrails
- Khoanh vùng khu vực “không đụng” (cores/), chỉ refactor trong app/.
- Bật logging chuẩn hóa, error handling nhất quán, và thêm metric/phép đo nhẹ (middleware) để quan sát ảnh hưởng refactor.
- Tạo profile test: đo thời gian request quan trọng trước refactor để có baseline.

Giai đoạn 1 – Chuẩn hóa cấu trúc và DI/dependencies
- Cố định cấu trúc module theo chuẩn: domain/repository/service/router/schemas.
- Chuẩn hóa Session/Unit of Work (UoW) + Repository pattern (chỉ trong app/).
- Chuẩn hóa dependencies FastAPI (get_settings, get_uow, get_session…) trong app/depends/.

Giai đoạn 2 – Nâng chuẩn SQLAlchemy 2.0 async
- Đưa toàn bộ database access sang AsyncSession + 2.0 style (select(), session.execute(), scalar_one(), …).
- Xóa dần mọi API cũ (.query, autocommit, hoặc session global).
- Tách transaction boundary bằng UoW; chấm dứt việc commit/rollback rải rác.

Giai đoạn 3 – Pydantic v2 + Pydantic-Settings
- Chuẩn hóa DTO/schema với Pydantic v2 (model_dump/model_validate, validators mới).
- Áp dụng BaseSettings với Pydantic-Settings 2.x, gom cấu hình vào Settings duy nhất, inject qua DI.

Giai đoạn 4 – Alembic migration hiện đại
- Chuẩn hóa env.py + script migration cho 2.0 style (compare_type, render_as_batch cho SQLite nếu cần).
- Quy trình migrate: tự động hóa trong CI/CD (tự kiểm tra, có rollback/backup).

Giai đoạn 5 – Error handling, logging, observability
- Middleware exception thống nhất -> response envelope chuẩn.
- Logging JSON, correlation-id, truy vết request.
- Cân nhắc OpenTelemetry về sau (traces + SQLAlchemy instrumentation).

Giai đoạn 6 – Testing & CI/CD
- Chuẩn hóa pytest async (httpx.AsyncClient), fixtures DB (transactional), seed dữ liệu qua fixtures/util.
- Bổ sung contract test nhẹ để đảm bảo OpenAPI ổn định (schema regression).
- Tối ưu pipeline Poetry + cache + lint (ruff) + test.

Giai đoạn 7 – Tối ưu và dọn dẹp
- Dọn code kế thừa: bỏ API cũ, tên hàm cũ, patterns sync.
- Tối ưu query nặng, thêm indexes/migration.
- Tài liệu hóa kiến trúc chuẩn, mẫu sử dụng UoW/Repo.

----------------------------------------
2) Kiến trúc chuẩn hoá cho brownfield

2.1. Tổ chức thư mục (tối giản, bám theo app/)
- app/
  - depends/: Khai báo dependencies FastAPI và factory cho Settings/Session/UoW.
    - <mcfile name="dependencies.py" path="/var/www/collaborator-be/app/depends/dependencies.py"></mcfile>
  - modules/
    - <feature>/
      - domain/: Entities, value objects (nếu dùng), interfaces (protocols).
      - repositories/: Repository impl dùng AsyncSession (không đụng cores/).
      - services/: Application services/Use cases, giao dịch qua UoW.
      - routers/: FastAPI routers (DTO vào/ra ở schemas bên dưới).
      - schemas/: Pydantic v2 DTOs (request/response), tách biệt ORM model.
  - utils/: Helper dùng chung cho test và runtime nhẹ.
    - <mcfile name="test_util.py" path="/var/www/collaborator-be/app/utils/test_util.py"></mcfile> (tiếp tục tận dụng)
  - v1/routers/: API gateway layer hiện tại có thể giữ, dần di chuyển vào modules/<feature>/routers khi ổn.

Nguyên tắc:
- ORM models (nếu đang ở app/db_models.py hoặc module/domain/models.py) để giữ raw mapping. DTO Pydantic để trao đổi API (tách rõ).
- Không chạm vào <mcfolder name="cores" path="/var/www/collaborator-be/cores"></mcfolder>. Nếu cores có adapter sẵn (ví dụ kết nối SQLAlchemy), chỉ wrap/consume từ app/depends.

2.2. Dependency Injection cho Settings và DB
- Settings duy nhất (Pydantic-Settings v2), inject qua FastAPI dependency.
- Session/UoW: dependency scope request. Không dùng session global hoặc “lưu trong biến module”.
- Route chỉ biết service/UoW + DTO, không biết AsyncSession trực tiếp.

2.3. Unit of Work và Repository
- UoW quản lý transaction boundary (begin/commit/rollback) một cách thống nhất.
- Repository chịu trách nhiệm query/command cụ thể cho aggregate.
- Service orchestrate luồng nghiệp vụ, gọi nhiều repository trong 1 UoW nếu cần.

----------------------------------------
3) Database với SQLAlchemy 2.0 async + Alembic

3.1. Khởi tạo engine + session (async v2)
- Tạo async engine (create_async_engine), dùng async_sessionmaker(expire_on_commit=False).
- Dependency get_session: “commit on success, rollback on exception”. Chỉ đóng/commit tại boundary (middleware hoặc dependency).
- Query 2.0 style:
  - result = await session.execute(select(Model).where(...))
  - obj = result.scalar_one_or_none()
- Eager load:
  - options(selectinload(Model.relation)) cho N+1 an toàn trong async.

Ví dụ dependency chuẩn (ý tưởng):
- get_settings() -> Settings
- get_session(settings) -> AsyncSession
- get_uow(session) -> UoW(session)

3.2. Transaction boundary với UoW (async)
- UoW là async context manager:
  - __aenter__: start
  - __aexit__: commit/rollback
- Service nhận uow: UnitOfWork, thao tác repository uow.repo.add()/get(), cuối cùng uow.commit() hoặc rely on __aexit__.

3.3. Migration với Alembic
- Với SQLite: bật render_as_batch=True trong env Alembic để hỗ trợ ALTER TABLE hạn chế.
- compare_type=True để phát hiện thay đổi type (thận trọng khi khác dialect).
- Migration scripts dùng op.* thay vì raw SQL khi có thể.
- Khuyến nghị: chạy migration trên sync engine trong Alembic (ổn định hơn), runtime app dùng async engine.

3.4. Pitfalls thường gặp
- Trộn sync/async API (vd: dùng session.query hoặc .add_all theo style 1.x).
- Quên await session.execute/commit -> “hỏng” transaction.
- Sử dụng lazy load “động” trong async context gây N+1 khó kiểm soát -> ưu tiên selectinload.
- Không tắt expire_on_commit -> đối tượng expired sau commit và cần roundtrip DB.

----------------------------------------
4) Pydantic v2 và Pydantic-Settings

4.1. Chuyển từ v1 sang v2: thay đổi chính
- .dict() -> .model_dump()
- .json() -> .model_dump_json()
- parse_obj / from_orm -> .model_validate(), ConfigDict(from_attributes=True)
- @validator -> @field_validator; @root_validator -> @model_validator(mode="before"/"after")
- FastAPI 0.116.x cũng loại bỏ/đổi tên một số tham số deprecated liên quan pydantic (ví dụ response_model_exclude/skip_defaults).

4.2. DTO/schema chuẩn
- Luôn đặt model_config = ConfigDict(from_attributes=True) cho DTO đọc từ ORM.
- Tách DTO request/response riêng, tránh tái sử dụng DTO đầu vào làm DTO đầu ra (ẩn trường nhạy cảm).
- Với PATCH/partial update: dùng DTO Optional[...] và khi apply dùng payload.model_dump(exclude_unset=True).

4.3. Pydantic-Settings 2.x
- BaseSettings + SettingsConfigDict(env_file=".env", extra="ignore")
- Tách nhóm config: DatabaseSettings, MailSettings, FeatureFlags… rồi compose vào AppSettings.
- Luôn inject Settings qua dependency trong route/service thay vì import thẳng module-level.

----------------------------------------
5) Error handling, logging, observability

5.1. Error handling thống nhất
- Dùng middleware (hoặc exception handlers) để:
  - Bắt domain errors -> HTTP status + body chuẩn.
  - Chuẩn hóa JSON body: code, message, detail, correlation_id, timestamp.
- Không raise HTTPException rải rác ở tầng repository/service; map domain errors tại layer interface.

5.2. Logging
- Cấu hình logging dựa trên logging.conf hiện có, dùng JSON formatter (nếu có thể).
- Thêm correlation-id middleware (gán vào log context).
- Không log secrets; mask PII.

5.3. Observability
- Sau khi ổn định, thêm OpenTelemetry (fastapi + sqlalchemy instrumentation) để có traces/metrics.
- Tối thiểu: đo latency theo route, tỉ lệ lỗi, số kết nối DB, pool metrics.

----------------------------------------
6) Testing chiến lược với pytest

6.1. Nguyên tắc
- Dùng pytest-asyncio cho async tests.
- httpx.AsyncClient để test API integration nhanh.
- Dùng fixtures để:
  - Cấp phát AsyncSession test (transaction rollback mỗi test).
  - Khởi tạo app test + override dependencies (get_settings/get_session/get_uow).
  - Seed dữ liệu qua fixtures hoặc util.

6.2. Tận dụng util có sẵn
- Dành cho E2E và test phức tạp: dùng mapping chuẩn hóa Profile
  - <mcfile name="test_util.py" path="/var/www/collaborator-be/app/utils/test_util.py"></mcfile> (get_profile_data_mapping, prepare_profile_for_test)
  - Model Profile trong <mcfolder name="profile module" path="/var/www/collaborator-be/app/modules/profile/"></mcfolder>

6.3. DB cho test
- SQLite file (đang có test_db.db) hoặc in-memory cho tốc độ; nếu cần logic Postgres đặc thù, cân nhắc testcontainers.
- Áp dụng transaction-per-test: mở transaction, chạy test, rollback để nhanh và cô lập.

6.4. CI/CD
- Poetry + cache .venv
- poetry run ruff + poetry run pytest
- Artifact test report (junit) nếu pipeline cần.

----------------------------------------
7) API docs và OpenAPI consistency

- Mỗi router/fn có summary, description, tags nhất quán theo module.
- response_model rõ ràng cho mọi endpoint (đặc biệt error envelope nếu chuẩn hóa).
- Tránh dùng Any, xác định schemas rõ ràng, version hóa API (v1, v2).
- Với danh sách lớn: phân trang chuẩn (page/page_size/cursor), schema pagination cố định.
- Duy trì operationId ổn định (theo module + action), hữu ích cho client codegen.

----------------------------------------
8) So sánh và ví dụ migration (Before → After)

8.1. SQLAlchemy 1.x style → 2.0 async style
- Before (1.x style, sync, query-api):
  - user = session.query(User).filter(User.id == user_id).one_or_none()
- After (2.0 style, async):
  - result = await session.execute(select(User).where(User.id == user_id))
  - user = result.scalar_one_or_none()

8.2. Pydantic v1 → v2
- Before (v1):
  - data.dict(), parse_obj(), @validator
- After (v2):
  - data.model_dump(), Model.model_validate(payload), @field_validator, @model_validator
  - model_config = ConfigDict(from_attributes=True) thay cho from_orm = True

8.3. FastAPI decorators & jsonable_encoder thay đổi nhỏ
- Bỏ tham số deprecated (skip_defaults), dùng exclude_unset/exclude_defaults/exclude_none tương ứng.

8.4. Alembic
- Before: env.py mặc định, chưa bật compare_type, chưa batch mode.
- After: env.py có compare_type=True, với SQLite bật render_as_batch=True; scripts dùng op.add_column/op.create_index…, pipeline chạy alembic upgrade head trước khi start app.

----------------------------------------
9) Mẫu/Pattern tái sử dụng

9.1. Dependency wiring (gợi ý)
- get_settings() -> AppSettings (Pydantic-Settings).
- get_engine(settings) -> Async engine (tạo 1 lần ở startup).
- get_session(engine) -> AsyncSession per-request (async generator).
- get_uow(session) -> UnitOfWork.

9.2. Repository pattern (async)
- add(entity), get_by_id(id), list(filters), exists(...), remove(entity)…
- Trả về entity domain (ORM entity) hoặc DTO mapping rõ ràng ở layer service.

9.3. Service pattern (application service)
- Hàm use-case atomic, nhận uow làm tham số hoặc inject.
- Không để service tự tạo session; luôn qua uow để kiểm soát giao dịch.

9.4. Error mapping
- DomainError -> HTTP 4xx/5xx tùy ngữ cảnh (via exception_handler).
- ValidationError từ Pydantic để FastAPI handle mặc định; nếu cần shape riêng, wrap RequestValidationError.

9.5. Test fixtures
- app_client (AsyncClient), session_test (AsyncSession), seed_profile (từ prepare_profile_for_test).
- Snapshot/Golden tests cho JSON response nếu cần kiểm soát schema.

----------------------------------------
10) Rủi ro & cách tránh (brownfield)

- Big bang refactor: tránh. Chia nhỏ, có feature toggles/compat layer, đo kiểm từng bước.
- Trộn sync/async: audit tất cả DB access, convert đồng bộ.
- Lệ thuộc vào global state (settings/session): chuyển sang DI.
- DTO và ORM lẫn nhau: tách rõ để an toàn thay đổi DB/validation.
- Migrate schema không có kiểm soát: luôn backup/trial-run trên staging, dùng Alembic scripts rõ ràng.
- Test yếu: bổ sung fixture chuẩn, E2E tối thiểu cho flow chính (import/mapping/collaborator…).

----------------------------------------
11) Checklist triển khai

Cấu trúc và DI
- [ ] Chuẩn hóa depends: get_settings, get_engine, get_session, get_uow trong <mcfile name="dependencies.py" path="/var/www/collaborator-be/app/depends/dependencies.py"></mcfile>.
- [ ] Tạo UnitOfWork (async) + Repository base trong app/, không đụng <mcfolder name="cores" path="/var/www/collaborator-be/cores"></mcfolder>.
- [ ] Route chỉ gọi service/UoW + DTO, không thao tác session trực tiếp.

SQLAlchemy 2.0 async
- [ ] Tạo async_engine + async_sessionmaker(expire_on_commit=False).
- [ ] Convert toàn bộ query sang select() + session.execute() + scalar_one_or_none().
- [ ] Sử dụng selectinload cho N+1; không rely lazy load mù.
- [ ] Giao dịch qua UoW, bỏ commit rải rác.

Alembic
- [ ] Bật compare_type=True; nếu SQLite bật render_as_batch=True trong env.py.
- [ ] Scripts dùng op.* API, hạn chế raw SQL.
- [ ] Thêm bước alembic upgrade head vào pipeline CI/CD/staging.

Pydantic v2 + Settings
- [ ] Thay .dict() → .model_dump(), parse_obj → model_validate.
- [ ] DTO có model_config = ConfigDict(from_attributes=True).
- [ ] BaseSettings với SettingsConfigDict(env_file=".env", extra="ignore"), inject qua DI.

Error handling & logging
- [ ] Exception handlers/middleware cho lỗi domain, response envelope nhất quán.
- [ ] Logging JSON + correlation-id, không log secrets.

Testing
- [ ] Thiết lập pytest-asyncio + httpx.AsyncClient.
- [ ] Fixtures cho session test (transaction rollback), override dependencies.
- [ ] Tận dụng <mcfile name="test_util.py" path="/var/www/collaborator-be/app/utils/test_util.py"></mcfile> (get_profile_data_mapping, prepare_profile_for_test).
- [ ] Test E2E các flow chính, thêm snapshot schema nếu cần.

API docs
- [ ] Điền summary/description/tags/response_model cho routers.
- [ ] Chuẩn hóa pagination schema cho list endpoints.

Quy trình
- [ ] Thêm benchmark cơ bản để so sánh trước/sau refactor.
- [ ] Tài liệu hóa patterns (UoW/Repo/DTO/DI) trong wiki nội bộ.
- [ ] Rollout theo module, theo dõi error rate/latency, rollback sẵn sàng.
