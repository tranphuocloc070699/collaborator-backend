from sqlalchemy import not_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import func

from app.modules.care_mode.application.schemas import SearchCriteria
from app.modules.care_mode.domain.models import AssociationCareMode, CareMode
from cores.model.paging import Page
from cores.repository.mysql_sqlalchemy_repository import BaseSQLAlchemyRepository


class CareModeRepository(BaseSQLAlchemyRepository[CareMode]):
    """Repository cho CareMode"""

    def __init__(self, db: AsyncSession):
        super().__init__(db, CareMode)

    async def handle_paginate(self, paging, search_criteria: SearchCriteria, options):
        query = select(self.model).options(*options)

        if search_criteria.mode:
            query = query.where(self.model.mode.ilike(f"%{search_criteria.mode}%"))

        if search_criteria.exclude_from_collaborator_id:
            collaborator_id = search_criteria.exclude_from_collaborator_id
            sub_q = select(AssociationCareMode.care_mode_id).where(
                AssociationCareMode.collaborator_id == collaborator_id
            )
            query = query.where(not_(self.model.id.in_(sub_q)))

        base_query = self.apply_filter(
            query, **search_criteria.model_dump(exclude_none=True)
        )

        # Áp dụng phân trang và sắp xếp
        query = self.apply_pagination(paging, base_query)
        query = self.apply_sorting(paging, query)

        entities = await self.execute_pagination_query(paging, base_query, query)
        return Page.create(entities, paging)

    async def record_max_value(self, column_name):
        query = select(func.max(getattr(self.model, column_name)))
        executed = await self.session.execute(query)
        return executed.scalar()

    async def find(
        self, id: int, *, options: list | None = None
    ) -> CareMode | None:
        return await self.get(id, options=options)

    async def create(self, data) -> CareMode:
        entity = await self.insert(data)
        return entity

    async def update_entity(self, id: int, data) -> CareMode | None:
        updated = await self.update(id, data)
        if not updated:
            return None
        return await self.get(id)

    async def delete_entity(self, id: int) -> CareMode | None:
        entity = await self.get(id)
        if not entity:
            raise ValueError(f"Entity with id {id} not found")
        deleted = await self.delete(id)
        if not deleted:
            raise ValueError(f"Failed to delete entity with id {id}")
        await self.session.refresh(entity)
        return entity

