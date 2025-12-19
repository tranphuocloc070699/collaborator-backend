from typing import Any

from sqlalchemy import String, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.collaborator.application.schemas import SearchCriteria
from app.modules.collaborator.domain.models import Collaborator
from app.modules.department.domain.models import Department
from cores.model.paging import Page
from cores.repository.mysql_sqlalchemy_repository import BaseSQLAlchemyRepository


class CollaboratorRepository(BaseSQLAlchemyRepository[Collaborator]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Collaborator)

    async def find_with_relationships(self, id):
        options = [
            selectinload(Collaborator.type),
            selectinload(Collaborator.proposer),
            selectinload(Collaborator.followers),
            selectinload(Collaborator.department).selectinload(Department.banbientap),
            selectinload(Collaborator.fields),
            selectinload(Collaborator.contents),
            selectinload(Collaborator.care_modes),
            # selectinload(Collaborator.transfers),
        ]

        # Bao gồm cả bản ghi đã soft-delete để phục vụ các workflow đặc thù
        return await super().get(id, options=options, with_trash=True)

    def apply_filter(self, base_query, **conditions: Any) -> Any:
        """Override apply_filter để xử lý tìm kiếm đặc biệt cho Collaborator"""
        # Kiểm tra database engine để sử dụng function phù hợp
        engine_name = self.session.bind.dialect.name

        for key, value in conditions.items():
            if value is not None:
                if key == "name_search":
                    # Tìm kiếm theo cả full_name và pen_name (JSON field)
                    if engine_name == "mysql":
                        # MySQL: sử dụng JSON_SEARCH
                        base_query = base_query.where(
                            or_(
                                self.model.full_name.ilike(f"%{value}%"),
                                func.json_search(
                                    self.model.pen_name, "one", f"%{value}%"
                                )
                                != None,
                            )
                        )
                    else:
                        # SQLite: sử dụng LIKE với CAST
                        base_query = base_query.where(
                            or_(
                                self.model.full_name.ilike(f"%{value}%"),
                                func.cast(self.model.pen_name, String).ilike(
                                    f"%{value}%"
                                ),
                            )
                        )
                elif key == "pen_name":
                    # Tìm kiếm trong JSON field pen_name
                    if engine_name == "mysql":
                        # MySQL: sử dụng JSON_SEARCH
                        base_query = base_query.where(
                            func.json_search(self.model.pen_name, "one", f"%{value}%")
                            != None
                        )
                    else:
                        # SQLite: sử dụng LIKE với CAST
                        base_query = base_query.where(
                            func.cast(self.model.pen_name, String).ilike(f"%{value}%")
                        )
                elif key == "full_name":
                    # Tìm kiếm theo full_name
                    base_query = base_query.where(
                        self.model.full_name.ilike(f"%{value}%")
                    )
                elif key == "field_ids":
                    # Tìm kiếm theo lĩnh vực cộng tác (relationship)
                    field_ids = self._parse_ids(value)
                    if field_ids:
                        from app.modules.field.domain.models import AssociationField

                        base_query = base_query.join(AssociationField).where(
                            AssociationField.field_id.in_(field_ids)
                        )
                elif key == "content_ids":
                    # Tìm kiếm theo nội dung cộng tác (relationship)
                    content_ids = self._parse_ids(value)
                    if content_ids:
                        from app.modules.content.domain.models import AssociationContent

                        base_query = base_query.join(AssociationContent).where(
                            AssociationContent.content_id.in_(content_ids)
                        )
                elif key == "care_mode_ids":
                    # Tìm kiếm theo chế độ chăm sóc (relationship)
                    care_mode_ids = self._parse_ids(value)
                    if care_mode_ids:
                        from app.modules.care_mode.domain.models import (
                            AssociationCareMode,
                        )

                        base_query = base_query.join(AssociationCareMode).where(
                            AssociationCareMode.care_mode_id.in_(care_mode_ids)
                        )
                elif key == "fields":
                    # Tìm kiếm theo text lĩnh vực cộng tác
                    from app.modules.field.domain.models import CollaborativeField

                    base_query = base_query.join(self.model.fields).where(
                        CollaborativeField.field.ilike(f"%{value}%")
                    )
                elif key == "contents":
                    # Tìm kiếm theo text nội dung cộng tác
                    from app.modules.content.domain.models import CollaborativeContent

                    base_query = base_query.join(self.model.contents).where(
                        CollaborativeContent.content.ilike(f"%{value}%")
                    )
                elif key == "care_modes":
                    # Tìm kiếm theo text chế độ chăm sóc
                    from app.modules.care_mode.domain.models import CareMode

                    base_query = base_query.join(self.model.care_modes).where(
                        CareMode.mode.ilike(f"%{value}%")
                    )
                else:
                    # Các field khác dùng logic mặc định (workplace, collaborator_department, etc.)
                    column = getattr(self.model, key, None)
                    if column:
                        if isinstance(value, str):
                            base_query = base_query.where(column.ilike(f"%{value}%"))
                        else:
                            base_query = base_query.where(column == value)

        return base_query

    def _parse_ids(self, ids_str: str) -> list[int]:
        """Parse comma-separated IDs string to list of integers"""
        if not ids_str:
            return []
        try:
            # Handle both comma-separated and single ID
            if "," in ids_str:
                return [
                    int(id_str.strip())
                    for id_str in ids_str.split(",")
                    if id_str.strip()
                ]
            else:
                return [int(ids_str.strip())]
        except (ValueError, AttributeError):
            return []

    async def handle_paginate(
        self, paging, search_criteria: SearchCriteria, options=None
    ):
        """Xử lý phân trang cho Collaborator theo pattern của FieldRepository"""
        if options is None:
            options = []

        query = select(self.model).options(*options)

        # Áp dụng các filter từ search_criteria nếu có
        if search_criteria:
            base_query = self.apply_filter(
                query, **search_criteria.model_dump(exclude_none=True)
            )
        else:
            base_query = query

        base_query = base_query.where(Collaborator.deleted_at == None)
        # Đảm bảo options được giữ lại sau khi apply filter
        if options:
            base_query = base_query.options(*options)

        # Áp dụng phân trang và sắp xếp
        query = self.apply_pagination(paging, base_query)
        query = self.apply_sorting(paging, query)

        entities = await self.execute_pagination_query(paging, base_query, query)
        return Page.create(entities, paging)
