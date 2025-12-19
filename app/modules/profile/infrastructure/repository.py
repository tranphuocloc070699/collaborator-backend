from typing import TYPE_CHECKING

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from cores.model.paging import Page
from cores.repository.mysql_sqlalchemy_repository import BaseSQLAlchemyRepository

if TYPE_CHECKING:
    from app.depends.factory import Employee
from app.modules.department.domain.models import Department
from app.modules.profile.application.schemas import SearchCriteria
from app.modules.profile.domain.models import CollaboratorFollower, Profile
from app.shared.enums.collaborator_enum import WorkflowEnum


class ProfileRepository(BaseSQLAlchemyRepository[Profile]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Profile)
        self.current_user = None

    def set_current_user(self, current_user: "Employee"):
        """Set current user after initialization to avoid circular import."""
        self.current_user = current_user

    async def create(self, data) -> Profile:
        """Create a new Profile entity.

        Accepts either a Pydantic BaseModel or a plain dict.
        """
        from pydantic import BaseModel as _PydanticBaseModel

        if isinstance(data, _PydanticBaseModel):
            entity = await self.insert(data)
        elif isinstance(data, dict):
            entity = self.model(**data)
            self.session.add(entity)
            await self.session.flush()
        else:
            # Assume already an ORM instance
            self.session.add(data)
            await self.session.flush()
            entity = data

        # Refresh to ensure all attributes are populated
        await self.session.refresh(entity)
        return entity

    async def get_collaborator_followers(
        self,
        collaborator_id: int,
        paging,
        search_criteria: SearchCriteria = None,
        query=None,
    ):
        # Join với bảng collaborator_follower để lấy những profile thực sự follow collaborator
        query = (
            select(Profile)
            .join(CollaboratorFollower, Profile.id == CollaboratorFollower.profile_id)
            .where(CollaboratorFollower.collaborator_id == collaborator_id)
        )

        # Không cần check quyền TruongPhong ở đây vì đã có middleware check permission
        # Chỉ cần lấy những profile thực sự follow collaborator này
        if search_criteria.full_name:
            query = query.where(
                Profile.full_name.ilike(f"%{search_criteria.full_name}%")
            )

        base_query = self.apply_filter(
            query, **search_criteria.model_dump(exclude_none=True)
        )

        # Áp dụng phân trang và sắp xếp
        query = self.apply_pagination(paging, base_query)
        query = self.apply_sorting(paging, query)

        entities = await self.execute_pagination_query(paging, base_query, query)
        return Page.create(entities, paging)

    async def get_list_banbientap(self, search_criteria):
        # Check if we're using SQLite or MySQL by examining the session bind
        statement = (
            select(Profile)
            .options(selectinload(Profile.departments))
            .where(
                text(f"""JSON_SEARCH(pro_dep_pos,
                    'one',
                    '{WorkflowEnum.TARGET_BTT_IDENTIFIER}',
                    NULL,
                    '$[*].position.identifier') IS NOT NULL
                        """)
            )
        )

        if search_criteria.full_name:
            statement = statement.where(
                Profile.full_name.ilike(f"%{search_criteria.full_name}%")
            )
        results = (await self.session.scalars(statement)).all()
        for item in results:
            item.departments = (
                await self.session.scalars(
                    select(Department)
                    .where(Department.pro_id == item.id)
                    .order_by(text("id desc"))
                )
            ).all()
        return results
