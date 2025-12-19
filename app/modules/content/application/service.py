from typing import TYPE_CHECKING, Any, Union

from app.modules.content.application.schemas import (
    CollaborativeContentIn,
    CollaborativeContentOut,
    CollaborativeContentUpdate,
    SearchCriteria,
)
from app.modules.content.domain.models import CollaborativeContent
from app.modules.content.infrastructure.repository import ContentRepository
from cores.model.paging import Page, PagingDTO

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession


class ContentService:
    """Service layer cho CollaborativeContent"""

    def __init__(self, db_or_repository: Union[ContentRepository, "AsyncSession"]) -> None:
        if isinstance(db_or_repository, ContentRepository):
            self.content_repository = db_or_repository
        else:
            # Assume it's a database session
            self.content_repository = ContentRepository(db_or_repository)

    async def handle_paginate(
        self, paging: PagingDTO, search_criteria: SearchCriteria | None = None
    ) -> Page[CollaborativeContentOut]:
        """Xử lý phân trang với tìm kiếm"""
        options: list[Any] = []
        # Nếu search_criteria là None, tạo một SearchCriteria mặc định
        if search_criteria is None:
            search_criteria = SearchCriteria()
        data = await self.content_repository.handle_paginate(
            paging, search_criteria, options=options
        )
        return data

    async def find(self, id: int) -> CollaborativeContent | None:
        """Tìm content theo ID"""
        options: list[Any] = []
        return await self.content_repository.find(id, options=options)

    async def create(self, data: CollaborativeContentIn) -> CollaborativeContent:
        """Tạo mới content"""
        return await self.content_repository.create(data)

    async def update(
        self, id: int, data: CollaborativeContentUpdate
    ) -> CollaborativeContent | None:
        """Cập nhật content"""
        return await self.content_repository.update_entity(id, data)

    async def delete(self, id: int) -> CollaborativeContent | None:
        """Xóa content"""
        return await self.content_repository.delete_entity(id)

    async def create_if_not_exist(
        self, search_criteria: dict, data: CollaborativeContentIn,
        return_existing: bool = True, with_commit: bool = True
    ) -> CollaborativeContent:
        """Tạo content nếu chưa tồn tại"""
        # Tìm kiếm content theo criteria
        if "content" in search_criteria:
            from sqlalchemy import select
            query = select(CollaborativeContent).where(
                CollaborativeContent.content == search_criteria["content"]
            )
            # Sử dụng session từ repository thay vì thuộc tính db
            result = await self.content_repository.session.execute(query)
            existing = result.scalar_one_or_none()

            if existing and return_existing:
                return existing

        # Tạo mới nếu không tồn tại
        return await self.create(data)
