from fastapi import HTTPException, status

from app.infrastructure.unit_of_work import UnitOfWork
from app.modules.care_mode.application.schemas import (
    CareModeIn,
    SearchCriteria,
)
from app.modules.care_mode.domain.models import CareMode
from cores.model.paging import Page, PagingDTO


class CareModeService:
    """Service layer cho CareMode module theo Clean Architecture pattern."""

    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def find(self, id: int, *, options: list | None = None) -> CareMode | None:
        """Tìm care mode theo ID."""
        return await self.uow.care_mode_repository.find(id, options=options)

    async def get(self, id: int, *, options: list | None = None) -> CareMode:
        """Lấy care mode theo ID, raise exception nếu không tìm thấy."""
        entity = await self.find(id, options=options)
        if not entity:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Không tìm thấy chế độ chăm sóc"
            )
        return entity

    async def create(self, data: CareModeIn) -> CareMode:
        """Tạo mới care mode."""
        async with self.uow:
            entity = await self.uow.care_mode_repository.create(data.model_dump())
            await self.uow.commit()
            return entity

    async def update(self, id: int, data: CareModeIn) -> CareMode:
        """Cập nhật care mode."""
        async with self.uow:
            entity = await self.uow.care_mode_repository.update_entity(
                id, data.model_dump(exclude_unset=True)
            )
            if not entity:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Không tìm thấy chế độ chăm sóc"
                )
            await self.uow.commit()
            return entity

    async def delete(self, id: int) -> CareMode:
        """Xóa care mode."""
        async with self.uow:
            entity = await self.uow.care_mode_repository.delete_entity(id)
            if not entity:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Không tìm thấy chế độ chăm sóc"
                )
            await self.uow.commit()
            return entity

    async def paginate(
        self,
        paging: PagingDTO,
        search_criteria: SearchCriteria,
        *,
        options: list | None = None
    ) -> Page[CareMode]:
        """Phân trang care modes."""
        return await self.uow.care_mode_repository.handle_paginate(
            paging, search_criteria, options or []
        )

    async def record_max_value(self, column_name: str):
        """Lấy giá trị max của một column."""
        return await self.uow.care_mode_repository.record_max_value(column_name)
