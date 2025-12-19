from typing import TYPE_CHECKING, Any, Union

from app.modules.field.application.schemas import (
    CollaborativeFieldIn,
    CollaborativeFieldOut,
    CollaborativeFieldUpdate,
    SearchCriteria,
)
from app.modules.field.domain.models import CollaborativeField
from app.modules.field.infrastructure.repository import FieldRepository
from cores.model.paging import Page, PagingDTO

if TYPE_CHECKING:
    from sqlalchemy.ext.asyncio import AsyncSession


class FieldService:
    """Service layer cho CollaborativeField"""

    def __init__(self, db_or_repository: Union[FieldRepository, "AsyncSession"]) -> None:
        if isinstance(db_or_repository, FieldRepository):
            self.field_repository = db_or_repository
        else:
            # Assume it's a database session
            self.field_repository = FieldRepository(db_or_repository)

    async def handle_paginate(
        self, paging: PagingDTO, search_criteria: SearchCriteria | None = None
    ) -> Page[CollaborativeFieldOut]:
        """Xử lý phân trang với tìm kiếm"""
        options: list[Any] = []
        # Nếu search_criteria là None, tạo một SearchCriteria mặc định
        if search_criteria is None:
            search_criteria = SearchCriteria()
        data = await self.field_repository.handle_paginate(
            paging, search_criteria, options=options
        )
        return data

    async def find(self, id: int) -> CollaborativeField | None:
        """Tìm field theo ID"""
        options: list[Any] = []
        return await self.field_repository.find(id, options=options)

    async def create(self, data: CollaborativeFieldIn) -> CollaborativeField:
        """Tạo mới field"""
        return await self.field_repository.create(data)

    async def update(
        self, id: int, data: CollaborativeFieldUpdate
    ) -> CollaborativeField | None:
        """Cập nhật field"""
        return await self.field_repository.update_entity(id, data)

    async def delete(self, id: int) -> CollaborativeField | None:
        """Xóa field"""
        return await self.field_repository.delete_entity(id)

    async def create_if_not_exist(
        self, search_criteria: dict, data: CollaborativeFieldIn,
        return_existing: bool = True, with_commit: bool = True
    ) -> CollaborativeField:
        """Tạo field nếu chưa tồn tại"""
        # Tìm kiếm field theo criteria
        if "field" in search_criteria:
            from sqlalchemy import select
            query = select(CollaborativeField).where(
                CollaborativeField.field == search_criteria["field"]
            )
            # Sử dụng session từ repository thay vì thuộc tính db
            result = await self.field_repository.session.execute(query)
            existing = result.scalar_one_or_none()

            if existing and return_existing:
                return existing

        # Tạo mới nếu không tồn tại
        return await self.create(data)


# Alias để tương thích với import cũ
CollaborativeFieldService = FieldService
