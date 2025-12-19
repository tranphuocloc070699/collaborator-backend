from fastapi import HTTPException, status
from sqlalchemy import select, text, update
from sqlalchemy.orm import selectinload

from app.depends.factory import Employee
from app.infrastructure.unit_of_work import UnitOfWork
from app.modules.authorization.application.policies import DepartmentPolicy
from app.modules.department.application.schemas import (
    DepartmentIn,
    DepartmentUpdate,
    SearchCriteria,
)
from app.modules.department.domain.models import Department
from app.modules.profile.domain.models import Profile
from app.shared.enums.collaborator_enum import WorkflowEnum
from cores.logger.logging import ApiLogger
from cores.model.paging import Page, PagingDTO


class DepartmentService:
    """Service layer cho Department với business logic"""

    def __init__(
        self, 
        uow: UnitOfWork, 
        employee: Employee, 
        department_policy: DepartmentPolicy | None = None
    ):
        self.uow = uow
        self.employee = employee
        self.department_policy = department_policy

    async def get_paginated_departments(
        self, paging: PagingDTO, search_criteria: SearchCriteria
    ) -> Page[Department]:
        """Lấy danh sách phòng ban có phân trang"""
        return await self.uow.department_repository.handle_paginate(
            paging, search_criteria, options=[]
        )

    async def get_department_by_id(self, department_id: int) -> Department | None:
        """Lấy phòng ban theo ID"""
        return await self.uow.department_repository.find(department_id)

    async def search(self, name: str) -> Department | None:
        """Tìm kiếm department theo tên (case-insensitive)"""
        name = name.strip()

        # Debug log
        from cores.logger.logging import ApiLogger

        # Sử dụng raw SQL với LOWER để tìm kiếm case-insensitive
        query = text("""
            SELECT id, name, pro_id, created_at, updated_at, deleted_at
            FROM department 
            WHERE LOWER(name) = LOWER(:name) AND deleted_at IS NULL
        """)

        result = await self.uow.session.execute(query, {"name": name})
        row = result.fetchone()

        if row:
            # Chuyển đổi row thành Department object
            return Department(
                id=row.id,
                name=row.name,
                pro_id=row.pro_id,
                created_at=row.created_at,
                updated_at=row.updated_at,
                deleted_at=row.deleted_at,
            )
        return None

    async def create_department(self, data: DepartmentIn) -> Department:
        """Tạo phòng ban mới"""
        # Kiểm tra pro_id có tồn tại không nếu được cung cấp
        if data.pro_id is not None:
            profile = await self.uow.profile_repository.get(str(data.pro_id))
            if profile is None:
                ApiLogger.warning(f"Profile không tồn tại với id: {data.pro_id}")
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Profile không tồn tại",
                )

        department = await self.uow.department_repository.create(data)
        await self.uow.commit()
        await self.uow.session.refresh(department)
        ApiLogger.info(f"Đã tạo phòng ban mới: {department.id}")
        return department

    async def update_department(
        self, department_id: int, data: DepartmentUpdate
    ) -> Department | None:
        """Cập nhật phòng ban"""
        department = await self.uow.department_repository.update_entity(
            department_id, data
        )
        await self.uow.commit()
        if department:
            await self.uow.session.refresh(department)
        return department

    async def delete_department(self, department_id: int) -> Department | None:
        """Xóa phòng ban"""
        department = await self.uow.department_repository.delete_entity(department_id)
        await self.uow.commit()
        if department:
            await self.uow.session.refresh(department)
        return department

    async def get_list_department_to_assign(
        self,
        employee,  # Deprecated parameter, kept for backward compatibility
        paging: PagingDTO,
        search_criteria: SearchCriteria,
    ) -> Page[Department]:
        """
        Lấy danh sách phòng ban để gán cho cộng tác viên
        Logic phụ thuộc vào role của user (sử dụng policy hoặc fallback Employee)
        """
        # Base query: chỉ lấy phòng ban có pro_id (có ban biên tập)
        query = select(Department).where(Department.pro_id.isnot(None))

        # Apply role-based filtering using helper method
        allowed_department_ids = self._get_allowed_department_ids()
        if allowed_department_ids is not None:
            query = query.where(Department.id.in_(allowed_department_ids))

        # Apply search criteria
        if search_criteria.name:
            query = query.where(Department.name.ilike(f"%{search_criteria.name}%"))

        # Execute with pagination
        base_query = query
        query = self.uow.department_repository.apply_pagination(paging, base_query)
        query = self.uow.department_repository.apply_sorting(paging, query)

        entities = await self.uow.department_repository.execute_pagination_query(
            paging, base_query, query
        )
        return Page.create(entities, paging)

    async def assign_department_in_charge(
        self, pro_id: int, dep_ids: list[int]
    ) -> bool:
        """
        Gán phòng ban phụ trách cho profile (ban biên tập)
        """
        # Load profile và validate bằng Python code
        profile: Profile = await self.uow.session.scalar(
            select(Profile)
            .options(selectinload(Profile.departments))
            .where(Profile.id == pro_id)
        )

        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found"
            )

        # Validate profile có quyền ban biên tập
        has_bbt_permission = False
        if profile.pro_dep_pos:
            import json

            try:
                dep_pos_data = (
                    json.loads(profile.pro_dep_pos)
                    if isinstance(profile.pro_dep_pos, str)
                    else profile.pro_dep_pos
                )

                for position in dep_pos_data:
                    if isinstance(position, dict) and "position" in position:
                        identifier = position["position"].get("identifier")
                        if identifier == WorkflowEnum.TARGET_BTT_IDENTIFIER:
                            has_bbt_permission = True
                            break
            except (json.JSONDecodeError, TypeError, KeyError):
                pass

        if not has_bbt_permission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile does not have BBT permission",
            )

        # Reset tất cả phòng ban hiện tại của profile này
        q_obj = (
            update(Department)
            .where(Department.pro_id == pro_id)
            .values({"pro_id": None})
        )
        await self.uow.session.execute(q_obj)

        # Gán phòng ban mới
        deps = await self.uow.department_repository.get_departments_by_ids(dep_ids)
        for dep in deps:
            dep.pro_id = pro_id

        await self.uow.commit()
        return True

    async def _validate_pro_id(self, pro_id: int):
        """
        Validate pro_id có quyền ban biên tập
        """
        # Kiểm tra database dialect để sử dụng câu query phù hợp
        engine = self.uow.session.get_bind()
        
        # MySQL-specific JSON_SEARCH query
        exists = await self.uow.session.scalar(
            select(Profile.id)
            .where(
                text(f"""JSON_SEARCH(pro_dep_pos,
                    'one',
                    '{WorkflowEnum.TARGET_BTT_IDENTIFIER}',
                    NULL,
                    '$[*].position.identifier') IS NOT NULL
                        """)
            )
            .where(Profile.id == pro_id)
        )

        if not exists:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Không tìm thấy ban biên tập id: {pro_id}",
            )

    # ------------------------------------------------------------------
    # Policy-based permission helpers (thay thế Employee logic)
    # ------------------------------------------------------------------

    def _can_view_department(self, department_id: int) -> bool:
        """Kiểm tra quyền xem phòng ban."""
        if self.department_policy:
            return self.department_policy.can_view(department_id)
        # Fallback to legacy Employee logic
        from app.depends.factory import AnyOne, TruongPhong
        
        if isinstance(self.employee, TruongPhong):
            return department_id == self.employee.head_dep_id
        elif isinstance(self.employee, AnyOne):
            return department_id in self.employee.dep_ids_of_current_user
        
        # Default: allow for other roles (like TrinhThiLe, BBT)
        return True

    def _get_allowed_department_ids(self) -> list[int] | None:
        """Lấy danh sách ID phòng ban được phép xem. None = tất cả."""
        if self.department_policy:
            # Policy sẽ trả về scope department_ids
            department_ids = self.department_policy.context.scopes.get("department_ids", [])
            return department_ids if department_ids else None
        
        # Fallback to legacy Employee logic
        from app.depends.factory import AnyOne, TruongPhong
        
        if isinstance(self.employee, TruongPhong):
            return [self.employee.head_dep_id]
        elif isinstance(self.employee, AnyOne):
            return self.employee.dep_ids_of_current_user
        
        # Default: None = tất cả (cho TrinhThiLe, BBT, etc.)
        return None
