from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.collaborator.domain.models import Collaborator
from app.modules.transfer.domain.models import Transfer
from cores.repository.mysql_sqlalchemy_repository import BaseSQLAlchemyRepository


class TransferRepository(BaseSQLAlchemyRepository[Transfer]):
    """Repository cho Transfer module theo Clean Architecture pattern."""

    def __init__(self, db: AsyncSession):
        super().__init__(db, Transfer)

    async def get_newest_by_collaborator_id(self, collaborator_id) -> Transfer:
        return await self.session.scalar(
            select(Transfer)
            .where(Transfer.collaborator_id == collaborator_id)
            .order_by(text("id desc"))
        )

    async def get_newest_by_collaborator(self, collaborator_id, employee) -> Transfer:
        from .ser_collaborator import CollaboratorService

        await employee.check_can_update(
            await CollaboratorService().find(collaborator_id)
        )

        return self.get_newest_by_collaborator_id(collaborator_id)

    async def get_by_collaborator(self, collaborator: Collaborator) -> Transfer:
        return await self.session.scalar(
            select(Transfer)
            .where(
                (Transfer.collaborator_id == collaborator.id)
                & (Transfer.from_target_id == collaborator.proposer_id)
            )
            .order_by(text("id desc"))
        )
