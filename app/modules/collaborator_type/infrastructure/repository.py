from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.collaborator_type.application.schemas import SearchCriteria
from app.modules.collaborator_type.domain.models import CollaboratorType
from cores.model.paging import Page
from cores.repository.mysql_sqlalchemy_repository import BaseSQLAlchemyRepository


class CollaboratorTypeRepository(BaseSQLAlchemyRepository[CollaboratorType]):
    """Repository cho CollaboratorType"""

    def __init__(self, db: AsyncSession):
        super().__init__(db, CollaboratorType)

    async def handle_paginate(self, paging, search_criteria: SearchCriteria, options=None):
        query = select(self.model)

        if search_criteria.type:
            query = query.where(self.model.type.ilike(f"%{search_criteria.type}%"))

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
    ) -> CollaboratorType | None:
        return await self.get(id, options=options)

    async def create(self, data) -> CollaboratorType:
        entity = await self.insert(data)
        # Đảm bảo các cột do DB sinh (id, created_at, updated_at) được nạp ngay sau khi flush
        # để tránh việc truy cập thuộc tính kích hoạt lazy load trong bối cảnh async -> MissingGreenlet
        await self.session.refresh(entity, attribute_names=["id", "created_at", "updated_at"])  # type: ignore[arg-type]
        return entity

    async def update_entity(self, id: int, data) -> CollaboratorType | None:
        updated = await self.update(id, data)
        if not updated:
            return None
        return await self.get(id)

    async def delete_entity(self, id: int) -> CollaboratorType | None:
        entity = await self.get(id)
        if not entity:
            raise ValueError(f"Entity with id {id} not found")
        # Tạo một copy của entity trước khi delete để tránh MissingGreenlet
        entity_copy = CollaboratorType(
            id=entity.id,
            type=entity.type,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            deleted_at=entity.deleted_at
        )
        deleted = await self.delete(id)
        if not deleted:
            raise ValueError(f"Failed to delete entity with id {id}")
        return entity_copy
