from sqlalchemy import not_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.content.application.schemas import SearchCriteria
from app.modules.content.domain.models import AssociationContent, CollaborativeContent
from cores.model.paging import Page
from cores.repository.mysql_sqlalchemy_repository import BaseSQLAlchemyRepository


class ContentRepository(BaseSQLAlchemyRepository[CollaborativeContent]):
    """Lớp dịch vụ xử lý logic, tương tác với database"""

    def __init__(self, db: AsyncSession):
        super().__init__(db, CollaborativeContent)

    async def handle_paginate(self, paging, search_criteria: SearchCriteria, options):
        query = select(self.model).options(*options)

        if search_criteria.content:
            query = query.where(self.model.content.ilike(f"%{search_criteria.content}%"))

        if search_criteria.exclude_from_collaborator_id:
            collaborator_id = search_criteria.exclude_from_collaborator_id
            sub_q = select(AssociationContent.content_id).where(
                AssociationContent.collaborator_id == collaborator_id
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

    async def find(
        self, id: int, *, options: list | None = None
    ) -> CollaborativeContent | None:
        return await self.get(id, options=options)

    async def create(self, data) -> CollaborativeContent:
        entity = await self.insert(data)
        return entity

    async def update_entity(self, id: int, data) -> CollaborativeContent | None:
        updated = await self.update(id, data)
        if not updated:
            return None
        return await self.get(id)

    async def delete_entity(self, id: int) -> CollaborativeContent | None:
        entity = await self.get(id)
        if not entity:
            raise ValueError(f"Entity with id {id} not found")
        # Tạo một copy của entity trước khi delete để tránh MissingGreenlet
        entity_copy = CollaborativeContent(
            id=entity.id,
            content=entity.content,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            deleted_at=entity.deleted_at
        )
        deleted = await self.delete(id)
        if not deleted:
            raise ValueError(f"Failed to delete entity with id {id}")
        return entity_copy
