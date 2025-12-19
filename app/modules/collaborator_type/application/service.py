from fastapi import HTTPException, status

from app.infrastructure.unit_of_work import UnitOfWork
from app.modules.collaborator_type.application.schemas import (
    CollaboratorTypeIn,
    SearchCriteria,
)
from app.modules.collaborator_type.domain.models import CollaboratorType
from cores.model.paging import Page, PagingDTO


class CollaboratorTypeService:
    """Service layer cho CollaboratorType module theo Clean Architecture pattern."""

    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def find(self, id: int, *, options: list | None = None) -> CollaboratorType | None:
        """Tìm collaborator type theo ID."""
        return await self.uow.collaborator_type_repository.find(id, options=options)

    async def get(self, id: int, *, options: list | None = None) -> CollaboratorType:
        """Lấy collaborator type theo ID, raise exception nếu không tìm thấy."""
        entity = await self.find(id, options=options)
        if not entity:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Không tìm thấy loại cộng tác viên"
            )
        return entity

    async def create(self, data: CollaboratorTypeIn) -> CollaboratorType:
        """Tạo mới collaborator type."""
        async with self.uow:
            entity = await self.uow.collaborator_type_repository.create(data.model_dump())
            await self.uow.commit()
            return entity

    async def create_if_not_exist(
        self,
        search_criteria: dict,
        data: dict | CollaboratorTypeIn,
        return_existing: bool = True,
        with_commit: bool = True
    ) -> CollaboratorType:
        """Tạo collaborator type nếu chưa tồn tại, hoặc trả về existing nếu đã có."""
        from app.modules.collaborator_type.domain.models import (
            CollaboratorType as CollaboratorTypeModel,
        )

        # Tìm kiếm theo criteria
        existing = None
        for key, value in search_criteria.items():
            if hasattr(CollaboratorTypeModel, key):
                existing = await self.uow.collaborator_type_repository.find_one_by(**{key: value})
                if existing:
                    break

        if existing and return_existing:
            return existing
        elif existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Loại cộng tác viên đã tồn tại"
            )

        # Tạo mới nếu chưa tồn tại
        if isinstance(data, dict):
            data = CollaboratorTypeIn(**data)

        if with_commit:
            return await self.create(data)
        else:
            # Tạo mà không commit - tạo entity từ dict
            entity = CollaboratorTypeModel(**data.model_dump())
            entity = await self.uow.collaborator_type_repository.insert(entity, with_commit=False)
            return entity

    async def update(self, id: int, data: CollaboratorTypeIn) -> CollaboratorType:
        """Cập nhật collaborator type."""
        async with self.uow:
            entity = await self.uow.collaborator_type_repository.update_entity(
                id, data.model_dump(exclude_unset=True)
            )
            if not entity:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Không tìm thấy loại cộng tác viên"
                )
            await self.uow.commit()
            return entity

    async def delete(self, id: int) -> CollaboratorType:
        """Xóa collaborator type."""
        async with self.uow:
            entity = await self.uow.collaborator_type_repository.delete_entity(id)
            if not entity:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Không tìm thấy loại cộng tác viên"
                )
            await self.uow.commit()
            return entity

    async def paginate(
        self,
        paging: PagingDTO,
        search_criteria: SearchCriteria,
        *,
        options: list | None = None
    ) -> Page[CollaboratorType]:
        """Phân trang collaborator types."""
        return await self.uow.collaborator_type_repository.handle_paginate(
            paging, search_criteria, options=options
        )
