from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.care_mode.domain.models import AssociationCareMode
from cores.repository.mysql_sqlalchemy_repository import BaseSQLAlchemyRepository


class AssociationCareModeRepository(BaseSQLAlchemyRepository[AssociationCareMode]):
    """Repository cho AssociationCareMode entity."""

    def __init__(self, db: AsyncSession):
        super().__init__(db, AssociationCareMode)

    async def delete_by_collaborator_id(self, collaborator_id: int) -> None:
        """Xóa tất cả association care mode của một collaborator."""
        stmt = delete(AssociationCareMode).where(
            AssociationCareMode.collaborator_id == collaborator_id
        )
        await self.session.execute(stmt)

    async def delete(self, col_id: int) -> None:
        """Xóa tất cả association care mode của một collaborator (alias method)."""
        await self.delete_by_collaborator_id(col_id)

    async def delete_by_collaborator_and_care_mode(
        self, collaborator_id: int, care_mode_id: int
    ) -> None:
        """Xóa association care mode cụ thể của một collaborator."""
        stmt = delete(AssociationCareMode).where(
            AssociationCareMode.collaborator_id == collaborator_id,
            AssociationCareMode.care_mode_id == care_mode_id,
        )
        await self.session.execute(stmt)

    async def find_by_collaborator_and_care_mode(
        self, collaborator_id: int, care_mode_id: int
    ) -> AssociationCareMode | None:
        """Tìm association theo collaborator_id và care_mode_id."""
        stmt = select(AssociationCareMode).where(
            AssociationCareMode.collaborator_id == collaborator_id,
            AssociationCareMode.care_mode_id == care_mode_id,
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
