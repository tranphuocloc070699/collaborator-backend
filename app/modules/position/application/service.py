from app.depends.factory import Employee
from app.infrastructure.unit_of_work import UnitOfWork
from app.modules.position.application.schemas import SearchCriteria
from app.modules.position.domain.models import Position
from cores.logger.logging import ApiLogger
from cores.model.paging import Page, PagingDTO


class PositionService:
    """Service layer cho Position với business logic"""

    def __init__(self, uow: UnitOfWork, employee: Employee):
        self.uow = uow
        self.employee = employee
        # Note: PositionService không có logic permission phức tạp nên không cần policy

    async def paginate(
        self, paging: PagingDTO, search_criteria: SearchCriteria, with_trash: bool = False
    ) -> Page[Position]:
        """Lấy danh sách chức vụ có phân trang"""
        ApiLogger.info(f"Lấy danh sách chức vụ với phân trang: {paging.model_dump()}")
        ApiLogger.info(f"Tiêu chí tìm kiếm: {search_criteria.model_dump()}")

        return await self.uow.position_repository.handle_paginate(
            paging, search_criteria, options=[]
        )

    async def get_position_by_id(self, position_id: int) -> Position | None:
        """Lấy chức vụ theo ID"""
        return await self.uow.position_repository.find(position_id)
