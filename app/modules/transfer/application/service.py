from typing import Any

from app.infrastructure.unit_of_work import UnitOfWork
from app.modules.transfer.domain.models import Transfer


class TransferService:
    """Service layer cho Transfer module theo Clean Architecture pattern."""

    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def get_newest_by_collaborator_id(self, collaborator_id: int) -> Transfer | None:
        """Lấy transfer mới nhất theo collaborator_id."""
        return await self.uow.transfer_repository.get_newest_by_collaborator_id(collaborator_id)

    async def get_by_collaborator(self, collaborator) -> Transfer | None:
        """Lấy transfer theo collaborator."""
        return await self.uow.transfer_repository.get_by_collaborator(collaborator)

    async def create(self, data: dict[str, Any], with_commit: bool = True) -> Transfer:
        """Tạo mới transfer."""
        # Tạo Transfer object từ data dict
        transfer = Transfer(**data)
        # Sử dụng insert method từ BaseSQLAlchemyRepository
        result = await self.uow.transfer_repository.insert(transfer)
        if with_commit:
            await self.uow.commit()
        return result
