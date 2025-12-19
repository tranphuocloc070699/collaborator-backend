from typing import Any

from fastapi import HTTPException
from sqlalchemy import and_, select

from app.infrastructure.unit_of_work import UnitOfWork
from app.modules.care_mode.domain.models import AssociationCareMode
from app.modules.collaborator.application.schemas import CareModeInsert
from app.modules.content.domain.models import AssociationContent
from app.modules.field.domain.models import AssociationField

# class BaseCollaboratorAssociationService:
#     def __init__(
#         self,
#         uow: UnitOfWork,
#     ) -> None:
#         self.uow = uow
#         self.col_repo = CollaboratorRepository(uow.db)
#         self.care_mode_service = CareModeService(uow.db)
#         self.association_care_mode_service = AssociationCareModeService(uow.db)
#         self.field_service = CollaborativeFieldService(uow.db)
#         self.content_service = CollaborativeContentService(uow.db)

# async def find_collaborator(self, id):
#     from .ser_collaborator import CollaboratorService
#     options = [
#     selectinload(Collaborator.association_care_modes).options(selectinload(AssociationCareMode.care_mode).load_only(CareMode.mode)),
#     selectinload(Collaborator.association_fields).options(
#         selectinload(AssociationField.field)
#         .load_only(CollaborativeField.field)
#         .options(selectinload(CollaborativeField.field_group).load_only('name'))
#     ),
#     selectinload(Collaborator.association_contents).options(
#         selectinload(AssociationContent.content).load_only(CollaborativeContent.content)
#     ),
#     selectinload(Collaborator.department),
# ]
#     collaborator = await CollaboratorService().find(id, options=options)
#     if not collaborator:
#         raise HTTPException(status_code=404, detail='Không tìm thấy CTV')
#     return collaborator


class CollaboratorFieldService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    async def handle_insert(self, id: int, data: Any, employee: Any | None = None, commit: bool = True) -> None:
        collaborator = await self.uow.collaborator_repository.get(id)
        if not collaborator:
            raise HTTPException(
                status_code=404, detail=f"Không tìm thấy hồ sơ ctv có id: {id}"
            )
        if employee is not None:
            await employee.check_can_update(collaborator)

        for field_data in data:
            field = await self.uow.field_repository.get(field_data.id)
            if not field:
                raise HTTPException(
                    status_code=422,
                    detail=f"Không tìm thấy lĩnh vực cộng tác có id: {field_data.id}",
                )

            association = await self.uow.session.scalar(
                select(AssociationField).where(
                    and_(
                        AssociationField.collaborator_id == id,
                        AssociationField.field_id == field.id,
                    )
                )
            )

            # if association:
            #     statement = update(AssociationField).where(and_(
            #         AssociationField.collaborator_id == id,
            #         AssociationField.field_id == field.id
            #     )).values(other_content=field_data.other_content)
            #     await self.db.execute(statement)
            # else:
            if not association:
                association = AssociationField(
                    collaborator_id=id,
                    field_id=field.id,
                    # other_content=field_data.other_content
                )
                self.uow.session.add(association)

        if commit:
            await self.uow.session.commit()

    async def handle_remove(self, id: int, data: Any, employee: Any | None = None) -> None:
        collaborator = await self.uow.collaborator_repository.find_with_relationships(
            id
        )
        if not collaborator:
            raise HTTPException(
                status_code=404, detail=f"Không tìm thấy hồ sơ ctv có id: {id}"
            )
        if employee is not None:
            await employee.check_can_update(collaborator)

        for field_id in data.field_ids:
            field = await self.uow.field_repository.find(field_id)
            if not field:
                raise HTTPException(
                    status_code=404,
                    detail=f"Không tìm thấy lĩnh vực cộng tác có id: {field_id}",
                )

            if field not in collaborator.fields:
                raise HTTPException(
                    status_code=422,
                    detail=f"Lĩnh vực có id: {field_id} không thuộc về CTV có id: {id}",
                )

            collaborator.fields.remove(field)

        await self.uow.commit()


class CollaboratorContentService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def handle_insert(self, id: int, data: Any, employee: Any | None = None, commit: bool = True) -> None:
        collaborator = await self.uow.collaborator_repository.get(id)
        if not collaborator:
            raise HTTPException(
                status_code=404, detail=f"Không tìm thấy hồ sơ ctv có id: {id}"
            )

        if employee is not None:
            await employee.check_can_update(collaborator)

        for content_data in data:
            content = await self.uow.content_repository.get(content_data.id)
            if not content:
                raise HTTPException(
                    status_code=422,
                    detail=f"Không tìm thấy nội dung cộng tác có id: {content_data.id}",
                )

            association = await self.uow.session.scalar(
                select(AssociationContent).where(
                    and_(
                        AssociationContent.collaborator_id == id,
                        AssociationContent.content_id == content.id,
                    )
                )
            )

            # if association:
            #     statement = update(AssociationContent).where(and_(
            #         AssociationContent.collaborator_id == id,
            #         AssociationContent.content_id == content.id
            #     )).values(other_content=content_data.other_content)
            #     await self.db.execute(statement)
            # else:
            if not association:
                association = AssociationContent(
                    collaborator_id=id,
                    content_id=content.id,
                    # ,other_content=content_data.other_content
                )
                self.uow.session.add(association)

        if commit:
            await self.uow.commit()

    async def handle_remove(self, id: int, data: Any, employee: Any | None = None, commit: bool = True) -> None:
        collaborator = await self.uow.collaborator_repository.get(id)
        if not collaborator:
            raise HTTPException(
                status_code=404, detail=f"Không tìm thấy hồ sơ ctv có id: {id}"
            )
        if employee is not None:
            await employee.check_can_update(collaborator)

        for content_id in data.content_ids:
            content = await self.uow.content_repository.find(content_id)
            if not content:
                raise HTTPException(
                    status_code=404,
                    detail=f"Không tìm thấy nội dung có id: {content_id}",
                )

            # Kiểm tra xem content có thuộc về collaborator không
            association = await self.uow.association_content_repository.find_by_collaborator_and_content(
                id, content_id
            )
            if not association:
                raise HTTPException(
                    status_code=422,
                    detail=f"Nội dung có id: {content_id} không thuộc về CTV có id: {id}",
                )

            await self.uow.association_content_repository.delete_by_collaborator_and_content(
                id, content_id
            )

        if commit:
            await self.uow.commit()


class CollaboratorCareModeService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def handle_insert(
        self,
        id: int,
        data: CareModeInsert,
        employee: Any | None = None,
        commit: bool = True,
        delete_col_care_mode: bool = False,
    ) -> None:
        collaborator = await self.uow.collaborator_repository.get(id)
        if not collaborator:
            raise HTTPException(
                status_code=404, detail=f"Không tìm thấy hồ sơ ctv có id: {id}"
            )

        if employee is not None:
            await employee.check_can_update(collaborator)

        if delete_col_care_mode is True:
            await self.uow.association_care_mode_repository.delete(col_id=id)

        for data_care_mode in data:
            field = await self.uow.care_mode_repository.get(data_care_mode.id)

            if not field:
                raise HTTPException(
                    status_code=422,
                    detail=f"Không tìm thấy chế độ chăm sóc có id: {data_care_mode.id}",
                )

            """Đã tồn tại thì update, chưa tồn tại thì insert"""
            is_exists = await self.uow.session.scalar(
                select(AssociationCareMode).where(
                    and_(
                        AssociationCareMode.collaborator_id == id,
                        AssociationCareMode.care_mode_id == field.id,
                    )
                )
            )
            # if is_exists:
            #     statement = update(AssociationCareMode).where(and_(AssociationCareMode.collaborator_id == id, AssociationCareMode.care_mode_id == field.id))\
            #         .values(collaborator_id=id, care_mode_id=field.id, other_content=data_care_mode.other_content)
            #     await self.db.execute(statement)
            # else:
            if not is_exists:
                association_field = AssociationCareMode(
                    collaborator_id=id,
                    care_mode_id=field.id,
                    # other_content=data_care_mode.other_content
                )
                self.uow.session.add(association_field)

        if commit == True:
            await self.uow.commit()

    async def handle_remove(self, id: int, data: Any, employee: Any | None = None, commit: bool = True) -> None:
        collaborator = await self.uow.collaborator_repository.find_with_relationships(
            id
        )
        if not collaborator:
            raise HTTPException(
                status_code=404, detail=f"Không tìm thấy hồ sơ ctv có id: {id}"
            )
        if employee is not None:
            await employee.check_can_update(collaborator)

        for care_mode_id in data.mode_ids:
            care_mode = await self.uow.care_mode_repository.find(care_mode_id)
            if not care_mode:
                # Trả về 422 để phù hợp kỳ vọng test khi id không hợp lệ
                raise HTTPException(
                    status_code=422,
                    detail=f"Không tìm thấy chế độ chăm sóc có id: {care_mode_id}",
                )

            # Kiểm tra xem care_mode có thuộc về collaborator không
            association = await self.uow.association_care_mode_repository.find_by_collaborator_and_care_mode(
                id, care_mode_id
            )
            if not association:
                raise HTTPException(
                    status_code=422,
                    detail=f"Chế độ chăm sóc có id: {care_mode_id} không thuộc về CTV có id: {id}",
                )

            await self.uow.association_care_mode_repository.delete_by_collaborator_and_care_mode(
                id, care_mode_id
            )
        if commit:
            await self.uow.commit()
