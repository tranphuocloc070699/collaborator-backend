from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.department.application.schemas import SearchCriteria
from app.modules.department.domain.models import Department
from cores.model.paging import Page
from cores.repository.mysql_sqlalchemy_repository import BaseSQLAlchemyRepository


class DepartmentRepository(BaseSQLAlchemyRepository[Department]):
    """Repository cho Department"""

    def __init__(self, db: AsyncSession):
        super().__init__(db, Department)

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

    async def find(self, id: int, *, options: list | None = None) -> Department | None:
        return await self.get(id, options=options)

    async def create(self, data) -> Department:
        entity = await self.insert(data)
        # Refresh để load tất cả attributes
        await self.session.refresh(entity)
        return entity

    async def update_entity(self, id: int, data) -> Department | None:
        updated = await self.update(id, data)
        if not updated:
            return None
        entity = await self.get(id)
        if entity:
            await self.session.refresh(entity)
        return entity

    async def delete_entity(self, id: int) -> Department | None:
        entity = await self.get(id)
        if not entity:
            return None
        deleted = await self.delete(id)
        if not deleted:
            return None
        return entity

    async def get_departments_with_pro_id(self) -> list[Department]:
        """Lấy danh sách phòng ban có pro_id (có ban biên tập)"""
        query = select(self.model).where(self.model.pro_id.isnot(None))
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_departments_by_ids(self, dep_ids: list[int]) -> list[Department]:
        """Lấy danh sách phòng ban theo IDs"""
        query = select(self.model).where(self.model.id.in_(dep_ids))
        result = await self.session.execute(query)
        return result.scalars().all()
