from collections.abc import AsyncIterator
from typing import Annotated, Any
import uuid

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from cores.component.sqlalchemy import async_session
from cores.logger.logging import ApiLogger


def get_session_factory() -> Any:
    return async_session


from app.modules.authorization.infrastructure.repository import AuthorizationRepository
from app.modules.care_mode.infrastructure.association_repository import (
    AssociationCareModeRepository,
)
from app.modules.care_mode.infrastructure.repository import CareModeRepository
from app.modules.collaborator.infrastructure.repository import CollaboratorRepository
from app.modules.collaborator_type.infrastructure.repository import (
    CollaboratorTypeRepository,
)
from app.modules.content.infrastructure.association_repository import (
    AssociationContentRepository,
)
from app.modules.content.infrastructure.repository import ContentRepository
from app.modules.department.infrastructure.repository import DepartmentRepository
from app.modules.field.infrastructure.repository import FieldRepository
from app.modules.field_group.infrastructure.repository import FieldGroupRepository
from app.modules.position.infrastructure.repository import PositionRepository
from app.modules.profile.infrastructure.repository import ProfileRepository
from app.modules.transfer.infrastructure.repository import TransferRepository


class UnitOfWork:
    """
    Lớp quản lý transaction và các repository theo mẫu Unit of Work.
    CHỈ chịu trách nhiệm quản lý transaction của database.
    """

    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
    ):
        self._session_factory = session_factory
        self._repositories: dict[str, Any] = {}
        self._uow_id = str(uuid.uuid4())

    async def __aenter__(self) -> "UnitOfWork":
        self.session: AsyncSession = self._session_factory()
        # Log mở session + dialect
        dialect = "unknown"
        try:
            engine = self.session.get_bind()
            dialect = getattr(engine.dialect, "name", "unknown")
        except Exception as e:
            pass
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            ApiLogger.error(
                f"[UoW {self._uow_id}] __aexit__ with exception -> rollback",
                exc_type.__name__ if hasattr(exc_type, "__name__") else str(exc_type),
                str(exc_val) if exc_val else "",
            )
            await self.session.rollback()
        else:
            # Chỉ commit transaction của database
            await self.session.commit()
        await self.session.close()

    async def refresh(self, model: Any):
        await self.session.refresh(model)

    async def commit(self):
        """Commit các thay đổi của transaction hiện tại xuống database."""
        await self.session.commit()

    async def rollback(self):
        """Rollback (hủy bỏ) các thay đổi của transaction hiện tại."""
        await self.session.rollback()

    def _get_repository(self, repo_name: str, repo_class: type):
        """
        Helper method để lấy repository từ cache hoặc tạo mới nếu chưa tồn tại.

        Args:
            repo_name: Tên của repository trong cache
            repo_class: Class của repository cần khởi tạo

        Returns:
            Instance của repository
        """
        if repo_name not in self._repositories:
            self._repositories[repo_name] = repo_class(self.session)
        return self._repositories[repo_name]

    # --------------------------------------------------------------------------
    # Các Repository được quản lý (Lazy-loaded properties)
    # --------------------------------------------------------------------------

    @property
    def field_repository(self) -> FieldRepository:
        """Trả về một instance của FieldRepository, tạo mới nếu chưa có."""
        return self._get_repository("field_repository", FieldRepository)

    @property
    def field_group_repository(self) -> FieldGroupRepository:
        """Trả về một instance của FieldGroupRepository, tạo mới nếu chưa có."""
        return self._get_repository("field_group_repository", FieldGroupRepository)

    @property
    def care_mode_repository(self) -> CareModeRepository:
        """Trả về một instance của CareModeRepository, tạo mới nếu chưa có."""
        return self._get_repository("care_mode_repository", CareModeRepository)

    @property
    def content_repository(self) -> ContentRepository:
        """Trả về một instance của ContentRepository, tạo mới nếu chưa có."""
        return self._get_repository("content_repository", ContentRepository)

    @property
    def department_repository(self) -> DepartmentRepository:
        """Trả về một instance của DepartmentRepository, tạo mới nếu chưa có."""
        return self._get_repository("department_repository", DepartmentRepository)

    @property
    def collaborator_type_repository(self) -> CollaboratorTypeRepository:
        """Trả về một instance của CollaboratorTypeRepository, tạo mới nếu chưa có."""
        return self._get_repository(
            "collaborator_type_repository", CollaboratorTypeRepository
        )

    @property
    def profile_repository(self) -> ProfileRepository:
        """Trả về một instance của ProfileRepository, tạo mới nếu chưa có."""
        return self._get_repository("profile_repository", ProfileRepository)

    @property
    def collaborator_repository(self) -> CollaboratorRepository:
        """Trả về một instance của CollaboratorRepository, tạo mới nếu chưa có."""
        return self._get_repository("collaborator_repository", CollaboratorRepository)

    @property
    def transfer_repository(self) -> TransferRepository:
        """Trả về một instance của TransferRepository, tạo mới nếu chưa có."""
        return self._get_repository("transfer_repository", TransferRepository)

    @property
    def association_care_mode_repository(self) -> AssociationCareModeRepository:
        """Trả về một instance của AssociationCareModeRepository, tạo mới nếu chưa có."""
        return self._get_repository(
            "association_care_mode_repository", AssociationCareModeRepository
        )

    @property
    def association_content_repository(self) -> AssociationContentRepository:
        """Trả về một instance của AssociationContentRepository, tạo mới nếu chưa có."""
        return self._get_repository(
            "association_content_repository", AssociationContentRepository
        )

    @property
    def position_repository(self) -> PositionRepository:
        """Trả về một instance của PositionRepository, tạo mới nếu chưa có."""
        return self._get_repository("position_repository", PositionRepository)

    @property
    def authorization_repository(self) -> AuthorizationRepository:
        """Trả về repository quản lý role/permission."""
        return self._get_repository("authorization_repository", AuthorizationRepository)


async def get_uow(
    factory: Any = Depends(get_session_factory),
) -> AsyncIterator[UnitOfWork]:
    async with UnitOfWork(factory) as uow:
        yield uow


UowDep = Annotated[UnitOfWork, Depends(get_uow)]
