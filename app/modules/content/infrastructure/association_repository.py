from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.content.domain.models import AssociationContent
from cores.repository.mysql_sqlalchemy_repository import BaseSQLAlchemyRepository


class AssociationContentRepository(BaseSQLAlchemyRepository[AssociationContent]):
    """Repository cho AssociationContent entity."""

    def __init__(self, db: AsyncSession):
        super().__init__(db, AssociationContent)

    async def delete_by_collaborator_id(self, collaborator_id: int) -> None:
        """Xóa tất cả association content của một collaborator."""
        stmt = delete(AssociationContent).where(
            AssociationContent.collaborator_id == collaborator_id
        )
        await self.session.execute(stmt)

    async def delete_by_collaborator_and_content(
        self, collaborator_id: int, content_id: int
    ) -> None:
        """Xóa association content cụ thể của một collaborator."""
        stmt = delete(AssociationContent).where(
            AssociationContent.collaborator_id == collaborator_id,
            AssociationContent.content_id == content_id,
        )
        await self.session.execute(stmt)

    async def find_by_collaborator_and_content(
        self, collaborator_id: int, content_id: int
    ) -> AssociationContent | None:
        """Tìm association theo collaborator_id và content_id."""
        stmt = select(AssociationContent).where(
            AssociationContent.collaborator_id == collaborator_id,
            AssociationContent.content_id == content_id,
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
