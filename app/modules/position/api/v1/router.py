from fastapi import APIRouter, Depends, status

from app.dependencies import PositionServiceDep
from app.modules.position.application.schemas import PositionBase, SearchCriteria
from cores.model.paging import Page, PagingDTO

router = APIRouter()


@router.get(
    "/",
    response_model=Page[PositionBase],
    status_code=status.HTTP_200_OK,
    description="Lấy danh sách chức vụ có phân trang",
)
async def paginate(
    service: PositionServiceDep,
    paging: PagingDTO = Depends(),
    search_criteria: SearchCriteria = Depends(),
):
    """API lấy danh sách chức vụ có phân trang và tìm kiếm"""
    data = await service.paginate(paging, search_criteria, with_trash=True)
    return data
