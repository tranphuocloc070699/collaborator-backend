from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.field_group.application.schemas import SearchCriteria
from app.modules.field_group.domain.models import FieldGroup
from cores.model.paging import Page
from cores.repository.mysql_sqlalchemy_repository import BaseSQLAlchemyRepository


class FieldGroupRepository(BaseSQLAlchemyRepository[FieldGroup]):
    """Repository cho FieldGroup"""

    def __init__(self, db: AsyncSession):
        super().__init__(db, FieldGroup)

    async def handle_paginate(self, paging, search_criteria: SearchCriteria, options):
        query = select(self.model).options(*options)

        if search_criteria.name:
            query = query.where(self.model.name.ilike(f"%{search_criteria.name}%"))

        base_query = self.apply_filter(
            query, **search_criteria.model_dump(exclude_none=True)
        )

        # Áp dụng phân trang và sắp xếp
        query = self.apply_pagination(paging, base_query)
        query = self.apply_sorting(paging, query)

        entities = await self.execute_pagination_query(paging, base_query, query)
        return Page.create(entities, paging)

    async def find(
        self, id: int, *, options: list | None = None
    ) -> FieldGroup | None:
        return await self.get(id, options=options)

    async def create(self, data) -> FieldGroup:
        entity = await self.insert(data)
        # Refresh to populate server_default columns (created_at/updated_at)
        await self.session.refresh(entity)
        return entity

    async def update_entity(self, id: int, data) -> FieldGroup | None:
        updated = await self.update(id, data)
        if not updated:
            return None
        return await self.get(id)

    async def delete_entity(self, id: int) -> FieldGroup | None:
        entity = await self.get(id)
        if not entity:
            raise ValueError(f"Entity with id {id} not found")
        deleted = await self.delete(id)
        if not deleted:
            raise ValueError(f"Failed to delete entity with id {id}")
        return entity
