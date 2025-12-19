from fastapi import Depends, FastAPI, status
from fastapi.middleware.cors import CORSMiddleware

# Import all models to ensure SQLAlchemy relationships are properly registered
import app.db_models  # noqa: F401
from app.modules.care_mode.api.v1.router import router as care_mode_router
from app.modules.collaborator.api.v1.router import router as collaborator_router
from app.modules.collaborator_type.api.v1.router import (
    router as collaborator_type_router,
)
from app.modules.content.api.v1.router import router as content_router
from app.modules.department.api.v1.router import router as department_router

# from app.modules.extraction.api.v1.router import router as extraction_router
from app.modules.field.api.v1.router import router as field_router
from app.modules.field_group.api.v1.router import router as field_group_router
from app.modules.position.api.v1.router import router as position_router

# from app.modules.profile.api.v1.api_sync import router as profile_sync_router
from cores.middleware.auth import check_permission_middleware
from cores.middleware.index import catch_exceptions_middleware
from app.middleware.diagnostic import diagnostic_logging_middleware
from cores.utils.log_router import router as log_router

desc = """Khởi tạo, quản lý api cho phần mềm Cộng tác viên Chuyên gia - chuyên viên"""

tags_metadata = [
    {"name": "Department", "description": "Quản lý phòng ban"},
    {"name": "Collaborator Type", "description": "Quản lý loại ctv"},
    {
        'name': 'Position',
        'description': 'Thông tin về chức vụ'
    },
    {"name": "Field Group", "description": "Nhóm lĩnh vực"},
    {"name": "Collaborator", "description": "Quản lý thông tin CTV chuyên gia"},
    {
        "name": "Collaborative Field",
        "description": "Quản lý thông tin về lĩnh vực cộng tác",
    },
    {
        "name": "Collaborative Content",
        "description": "Quản lý thông tin về nội dung cộng tác",
    },
    {"name": "Care Mode", "description": "Quản lý thông tin về chế độ chăm sóc"},
    {"name": "Sync", "description": "Đồng bộ data"},
    {"name": "Logs", "description": "Quản lý và xem log files"},
]

app = FastAPI(
    debug=True,
    title="Collaborator Service API",
    description=desc,
    version="1",
    openapi_tags=tags_metadata,
    docs_url="/docs",
    redoc_url="/redoc",
)

# SENTRY_ENABLE = config("SENTRY_ENABLE", cast=bool)
# if config("SENTRY_ENABLE", cast=bool):
#     import sentry_sdk
#
#     sentry_sdk.init(
#         dsn=config("SENTRY_DNS"),
#         # Set traces_sample_rate to 1.0 to capture 100%
#         # of transactions for performance monitoring.
#         traces_sample_rate=1.0,
#         # Set profiles_sample_rate to 1.0 to profile 100%
#         # of sampled transactions.
#         # We recommend adjusting this value in production.
#         profiles_sample_rate=1.0,
#     )

origins = ["*"]

# Đặt diagnostic middleware bọc ngoài để luôn ghi log
app.middleware("http")(diagnostic_logging_middleware)
app.middleware("http")(catch_exceptions_middleware)


@app.get("/sentry-debug")
async def trigger_error():
    division_by_zero = 1 / 0


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    department_router,
    prefix="/departments",
    tags=["Department"],
    responses={status.HTTP_404_NOT_FOUND: {"description": "Not found"}},
    dependencies=[Depends(check_permission_middleware)],
)

app.include_router(
    collaborator_type_router,
    prefix="/collaborator-types",
    tags=["Collaborator Type"],
    responses={status.HTTP_404_NOT_FOUND: {"description": "Not found"}},
    dependencies=[Depends(check_permission_middleware)],
)

app.include_router(
    position_router,
    prefix="/positions",
    tags=["Position"],
    responses={status.HTTP_404_NOT_FOUND: {"description": "Not found"}},
    dependencies=[Depends(check_permission_middleware)],
)

app.include_router(
    field_group_router,
    prefix="/field-group",
    tags=["Field Group"],
    responses={status.HTTP_404_NOT_FOUND: {"description": "Not found"}},
    dependencies=[Depends(check_permission_middleware)],
)

app.include_router(
    collaborator_router,
    prefix="/collaborator",
    tags=["Collaborator"],
    responses={status.HTTP_404_NOT_FOUND: {"description": "Not found"}},
    dependencies=[Depends(check_permission_middleware)],
)

app.include_router(
    field_router,
    prefix="/collaborative-field",
    tags=["Collaborative Field"],
    responses={status.HTTP_404_NOT_FOUND: {"description": "Not found"}},
    dependencies=[Depends(check_permission_middleware)],
)

app.include_router(
    content_router,
    prefix="/collaborative-content",
    tags=["Collaborative Content"],
    responses={status.HTTP_404_NOT_FOUND: {"description": "Not found"}},
    dependencies=[Depends(check_permission_middleware)],
)

app.include_router(
    care_mode_router,
    prefix="/care-mode",
    tags=["Care Mode"],
    dependencies=[Depends(check_permission_middleware)],
    responses={status.HTTP_404_NOT_FOUND: {"description": "Not found"}},
)

# app.include_router(
#     extraction_router,
#     # dependencies=[Depends(authorization_helper_v2.check_access)],
#     prefix="/data-extraction",
#     tags=["Data Extraction"],
#     responses={status.HTTP_404_NOT_FOUND: {"description": "Not found"}},
#     dependencies=[Depends(check_permission_middleware)],
# )
# app.include_router(
#     profile_sync_router,
#     dependencies=[Depends(check_permission_middleware)],
#     prefix="/sync",
#     tags=["Sync"],
#     responses={status.HTTP_404_NOT_FOUND: {"description": "Not found"}},
# )

# Log router - không cần check_permission_middleware vì đã có authentication riêng
app.include_router(
    log_router,
    prefix="/api",
    tags=["Logs"],
    responses={status.HTTP_404_NOT_FOUND: {"description": "Not found"}},
)

@app.get("/health", tags=["System"])
async def health():
    """
    Simple healthcheck endpoint to verify service is running
    """
    return {"status": "ok"}
