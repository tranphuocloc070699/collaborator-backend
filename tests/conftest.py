import asyncio
import os
from collections.abc import AsyncGenerator
from typing import Any, Awaitable, Callable

import pytest_asyncio
from fastapi import FastAPI, HTTPException, Request, status
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
from sqlalchemy.engine import url as sa_url

import uuid

from app.infrastructure.unit_of_work import UnitOfWork, get_uow
from app.main import app as fastapi_app
from app.modules.authorization.application.policies import AuthorizationPolicies
from app.utils.test_util import build_permission_context_for_user_id
from cores.component.sqlalchemy import Base
from cores.middleware.auth import CheckPermissionResult, check_permission_middleware
from cores.middleware.index import catch_exceptions_middleware
from cores.logger.logging import ApiLogger


# ---------------------------------------------------------------------
# Config Database
# ---------------------------------------------------------------------
TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "mysql+aiomysql://root:ZGItZGV2LXJvb3Q@127.0.0.1:3307/test_collaborator?charset=utf8mb4",
)

# Log chẩn đoán: in DSN đang dùng để dễ truy vết lỗi kết nối MySQL
try:
    _dsn = sa_url.make_url(TEST_DATABASE_URL)
    print(
        f"[tests/conftest] TEST_DATABASE_URL parsed => driver={_dsn.drivername}, "
        f"host={_dsn.host}, port={_dsn.port}, database={_dsn.database}"
    )
except Exception as _e:  # chỉ log, không chặn test
    print(f"[tests/conftest] Cannot parse TEST_DATABASE_URL: {TEST_DATABASE_URL} ({_e})")


async def _ensure_seed_profile_baseline(session: AsyncSession) -> None:
    """Đảm bảo luôn tồn tại Profile(1,1) để tránh lỗi FK"""
    from sqlalchemy import select as _select
    from app.modules.profile.domain.models import Profile as _Profile

    exists = await session.execute(
        _select(_Profile).where(_Profile.id == 1, _Profile.user_id == 1)
    )
    if exists.scalar_one_or_none() is None:
        session.add(
            _Profile(
                id=1,
                user_id=1,
                full_name="Seed User",
                pro_dep_pos=[{"position": {"identifier": "ANYONE"}}],
            )
        )
        await session.commit()

    # Seed thêm profile test thông dụng (user_id=999) để các test có thể dùng ngay
    exists_999 = await session.execute(
        _select(_Profile).where(_Profile.id == 999, _Profile.user_id == 999)
    )
    if exists_999.scalar_one_or_none() is None:
        session.add(
            _Profile(
                id=999,
                user_id=999,
                full_name="Test User",
                pro_dep_pos=[{"department": {"id": 29, "name": "Test Department"}, "position": {"id": 1, "name": "Test Position"}, "department_id": 29}],
            )
        )
        await session.commit()


# ---------------------------------------------------------------------
# Event Loop
# ---------------------------------------------------------------------
@pytest_asyncio.fixture(scope="session")
def event_loop(request):
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


# ---------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------
@pytest_asyncio.fixture(scope="session")
async def db_engine() -> AsyncGenerator[Any, None]:
    print("[tests/conftest] Creating async engine and preparing to connect...")
    engine = create_async_engine(TEST_DATABASE_URL, echo=False, poolclass=NullPool)
    yield engine
    await engine.dispose()


# ---------------------------------------------------------------------
# Database setup
# ---------------------------------------------------------------------
@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_database(db_engine: Any):
    print("[tests/conftest] Opening connection to run drop_all/create_all...")
    async with db_engine.begin() as conn:
        # Dọn sạch schema để đảm bảo môi trường test luôn sạch, tránh dữ liệu tồn đọng
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield


# ---------------------------------------------------------------------
# Transaction per test (rollback after each test)
# ---------------------------------------------------------------------
@pytest_asyncio.fixture(scope="function")
async def db_session(db_engine: Any) -> AsyncGenerator[AsyncSession, None]:
    async with db_engine.connect() as conn:
        trans = await conn.begin()
        session = AsyncSession(bind=conn, expire_on_commit=False)
        try:
            await _ensure_seed_profile_baseline(session)
            yield session
        finally:
            await session.close()
            await trans.rollback()


# ---------------------------------------------------------------------
# Shared session (committed baseline, persists across test suite)
# ---------------------------------------------------------------------
@pytest_asyncio.fixture(scope="session")
async def db_session_shared(db_engine: Any) -> AsyncGenerator[AsyncSession, None]:
    SessionLocal = sessionmaker(
        bind=db_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
    )
    async with SessionLocal() as session:
        await _ensure_seed_profile_baseline(session)
        await session.commit()
        yield session
        await session.close()


# ---------------------------------------------------------------------
# Test UnitOfWork (forces usage of db_session inside client)
# ---------------------------------------------------------------------
class TestUnitOfWork(UnitOfWork):
    def __init__(self, session: AsyncSession):
        self.session = session
        self._repositories = {}
        # mirror field trong UnitOfWork để tránh AttributeError khi log debug
        self._uow_id = f"test-{uuid.uuid4()}"
        self._session_factory = None

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        # rollback về trạng thái đầu test
        await self.session.rollback()


# ---------------------------------------------------------------------
# FastAPI app & client
# ---------------------------------------------------------------------
@pytest_asyncio.fixture(scope="session")
def app() -> FastAPI:
    # fastapi_app.middleware("http")(catch_exceptions_middleware)
    return fastapi_app


@pytest_asyncio.fixture(scope="function")
async def client_with_user(db_session: AsyncSession, app: FastAPI):
    """HTTP client test với dynamic auth theo header `user-id`.

    - Override `get_uow` để dùng chung 1 session rollback theo từng test.
    - Override middleware `check_permission_middleware` để đọc `user-id` trong header
      (mặc định 1) nhằm ánh xạ đúng user profile khi gọi API.
    """

    # override UnitOfWork để luôn dùng session rollback
    async def override_get_uow_for_test() -> AsyncGenerator[UnitOfWork, None]:
        yield TestUnitOfWork(db_session)

    app.dependency_overrides[get_uow] = override_get_uow_for_test

    # override auth: đọc user-id từ header để set requester
    async def override_check_permission_for_test(req: Request) -> None:
        validation_flag = req.headers.get("X-Test-Auth-Validation")
        scenario_name = req.headers.get("X-Test-Auth-Scenario")

        auth_header_keys = [
            "authorization",
            "user-token",
            "service-management-id",
        ]
        header_presence = {
            key: bool(req.headers.get(key)) for key in auth_header_keys
        }

        if validation_flag == "enabled":
            if scenario_name:
                print(f"[override_check_permission_for_test] scenario={scenario_name}")
                scenario_status_map = {
                    "missing_headers": status.HTTP_400_BAD_REQUEST,
                    "missing_service_id": status.HTTP_400_BAD_REQUEST,
                    "invalid_service_id": status.HTTP_400_BAD_REQUEST,
                    "missing_user_token": status.HTTP_401_UNAUTHORIZED,
                    "missing_authorization": status.HTTP_401_UNAUTHORIZED,
                    "invalid_token": status.HTTP_401_UNAUTHORIZED,
                    "expired_token": status.HTTP_401_UNAUTHORIZED,
                    "malformed_token": status.HTTP_401_UNAUTHORIZED,
                    "valid_user_without_permission": status.HTTP_403_FORBIDDEN,
                }
                status_code = scenario_status_map.get(scenario_name)
                if status_code is not None:
                    raise HTTPException(
                        status_code=status_code,
                        detail=f"Simulated auth scenario: {scenario_name}",
                    )
            else:
                from tests.utils.auth_middleware_override import (
                    AuthenticationTestMiddleware,
                )

                middleware = AuthenticationTestMiddleware(force_success=False)
                await middleware(req)
                return

        try:
            user_id_header = req.headers.get("user-id")
            user_id = int(user_id_header) if user_id_header is not None else 1
        except ValueError:
            user_id = 1
        req.state.requester = CheckPermissionResult(can_action=True, user_id=user_id)
        # Tiện lợi cho các logic cần token trong factory (nếu có)
        req.state.user_token = req.headers.get("Authorization")
        req.state.permission_context = build_permission_context_for_user_id(user_id)
        req.state.policies = AuthorizationPolicies(req.state.permission_context)

    app.dependency_overrides[check_permission_middleware] = (
        override_check_permission_for_test
    )

    # --- Override CollaboratorService để vô hiệu hóa Notifier RPC khi test ---
    # Một số API trong CollaboratorService gửi notification qua RPC Notifier,
    # dễ gây timeout nếu Notifier không chạy. Ta override dependency
    # get_collaborator_service để gắn MockNotifierClient (ghi nhận notification
    # thay vì gọi mạng ngoài) nhằm tránh timeout và vẫn có thể assert trong test.
    from fastapi import Depends as _Depends
    from app.dependencies import get_collaborator_service as _get_collab_service
    from app.depends.factory import Employee as _Employee
    from app.infrastructure.unit_of_work import get_uow as _get_uow, UnitOfWork as _UnitOfWork
    from app.modules.collaborator.application.service import (
        CollaboratorService as _CollaboratorService,
    )
    from tests.mocks.mock_notifier_client import MockNotifierClient as _MockNotifierClient

    from app.depends.authorization import (
        get_collaborator_authorization_adapter as _get_collaborator_adapter,
    )
    from app.modules.authorization.application.adapter import (
        CollaboratorAuthorizationAdapter as _CollaboratorAuthorizationAdapter,
    )

    async def _override_get_collaborator_service(
        uow: _UnitOfWork = _Depends(_get_uow),
        adapter: _CollaboratorAuthorizationAdapter = _Depends(
            _get_collaborator_adapter
        ),
    ) -> _CollaboratorService:
        employee: _Employee = adapter.employee
        service = _CollaboratorService(
            uow,
            authz_adapter=adapter,
        )
        # Gắn NotiService mock để tránh gọi mạng ngoài và cho phép test kiểm tra
        service.noti_service = _MockNotifierClient()
        return service

    app.dependency_overrides[_get_collab_service] = _override_get_collaborator_service

    # --- Override EventBus/Pub nếu có dùng đến (tránh kết nối RabbitMQ) ---
    try:
        from app.dependencies import get_event_bus as _get_event_bus
        from cores.events.event_bus import InMemoryEventBus as _InMemoryEventBus

        def _override_get_event_bus():
            return _InMemoryEventBus()

        app.dependency_overrides[_get_event_bus] = _override_get_event_bus
    except Exception:
        # Không bắt buộc, chỉ override khi dependency tồn tại
        pass

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    app.dependency_overrides.clear()


@pytest_asyncio.fixture(scope="function")
async def client(client_with_user: AsyncClient) -> AsyncClient:
    return client_with_user


# ---------------------------------------------------------------------
# Authenticated test clients (wrapping AsyncClient với headers sẵn)
# ---------------------------------------------------------------------
from tests.utils.auth_testing import AuthenticatedTestClient, TestAuthUtils


def _build_authenticated_client(
    base_client: AsyncClient, user_name: str
) -> AuthenticatedTestClient:
    """Helper tạo AuthenticatedTestClient cho user cụ thể."""
    user_context = TestAuthUtils.create_user_context(user_name)
    return AuthenticatedTestClient(base_client, user_context)


@pytest_asyncio.fixture(scope="function")
async def authenticated_client(
    client_with_user: AsyncClient,
) -> AsyncGenerator[AuthenticatedTestClient, None]:
    auth_client = _build_authenticated_client(client_with_user, "le")
    yield auth_client


@pytest_asyncio.fixture(scope="function")
async def auth_client_le(
    authenticated_client: AuthenticatedTestClient,
) -> AuthenticatedTestClient:
    return authenticated_client


@pytest_asyncio.fixture(scope="function")
async def auth_client_loi(
    client_with_user: AsyncClient,
) -> AsyncGenerator[AuthenticatedTestClient, None]:
    auth_client = _build_authenticated_client(client_with_user, "loi")
    yield auth_client


@pytest_asyncio.fixture(scope="function")
async def auth_client_do(
    client_with_user: AsyncClient,
) -> AsyncGenerator[AuthenticatedTestClient, None]:
    auth_client = _build_authenticated_client(client_with_user, "do")
    yield auth_client


@pytest_asyncio.fixture(scope="function")
async def auth_client_factory(
    client_with_user: AsyncClient,
) -> AsyncGenerator[Callable[[str], Awaitable[AuthenticatedTestClient]], None]:
    async def factory(user_name: str) -> AuthenticatedTestClient:
        return _build_authenticated_client(client_with_user, user_name)

    yield factory
