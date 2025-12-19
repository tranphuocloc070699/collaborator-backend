from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.position.application.schemas import SearchCriteria
from app.modules.position.domain.models import Position
from cores.logger.logging import ApiLogger
from cores.model.paging import Page
from cores.repository.mysql_sqlalchemy_repository import BaseSQLAlchemyRepository


class PositionRepository(BaseSQLAlchemyRepository[Position]):
    """Repository cho Position"""

    def __init__(self, db: AsyncSession):
        # Kiểm tra xem bind có url attribute không (AsyncEngine có, AsyncConnection không)
        super().__init__(db, Position)

    async def handle_paginate(
        self, paging, search_criteria: SearchCriteria, options=None
    ):
        if options is None:
            options = []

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

    async def find(self, id: int, *, options: list | None = None) -> Position | None:
        return await self.get(id, options=options)

    async def create(self, data) -> Position:
        entity = await self.insert(data)
        # Refresh để load tất cả attributes
        await self.session.refresh(entity)
        return entity

    async def update_entity(self, id: int, data) -> Position | None:
        success = await self.update(id, data)
        if success:
            return await self.find(id)
        return None

    async def delete_entity(self, id: int) -> Position | None:
        entity = await self.find(id)
        if entity:
            await self.delete(id)
            return entity
        return None
