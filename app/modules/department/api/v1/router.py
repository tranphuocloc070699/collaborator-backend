from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import DepartmentServiceDep, UowDep
from app.modules.department.application.schemas import (
    BBTSearchCriteria,
    DepartmentIn,
    DepartmentInchargeIn,
    DepartmentOut,
    DepartmentUpdate,
    SearchCriteria,
)

# DepartmentService is imported via DepartmentServiceDep
from cores.model.base_model import DataResponse
from cores.model.paging import Page, PagingDTO

router = APIRouter()


# DepartmentServiceDep is imported from app.dependencies


@router.get(
    "/list-department-to-assign",
    response_model=Page[DepartmentOut],
    status_code=status.HTTP_200_OK,
    description="Lấy danh sách phòng ban cộng tác để gán cho ctv",
)
async def get_list_department_to_assign(
    service: DepartmentServiceDep,
    paging: PagingDTO = Depends(),
    search_criteria: SearchCriteria = Depends(),
):
    # Tạm thời sử dụng mock employee cho test
    # TODO: Cần refactor để sử dụng proper dependency injection
    mock_employee = {"id": 1, "role": "admin"}

    data = await service.get_list_department_to_assign(
        mock_employee, paging, search_criteria
    )
    return data


@router.get(
    "/banbientap",
    status_code=status.HTTP_200_OK,
    description="Lấy danh sách ban biên tập",
)
async def get_list_banbientap(
    uow: UowDep,
    search_criteria: BBTSearchCriteria = Depends(),
):
    # TODO: Implement search criteria for BBT
    data = await uow.profile_repository.get_list_banbientap(search_criteria)
    # Chuyển SQLAlchemy model thành dict đơn giản để trả về JSON hợp lệ
    serialized = [
        {
            "id": p.id,
            "user_id": p.user_id,
            "full_name": p.full_name,
        }
        for p in data
    ]
    return DataResponse().success_response(serialized)


@router.post(
    "/profile/{pro_id}/department-in-charge",
    response_model=DataResponse[bool],
    status_code=status.HTTP_201_CREATED,
    description="Gán phòng ban phụ trách cho profile",
)
async def assign_department_in_charge(
    pro_id: int,
    data: DepartmentInchargeIn,
    service: DepartmentServiceDep,
):
    result = await service.assign_department_in_charge(pro_id, data.dep_ids)
    return DataResponse().success_response(result)


@router.get(
    "/",
    response_model=Page[DepartmentOut],
    status_code=status.HTTP_200_OK,
)
async def paginate(
    uow: UowDep,
    service: DepartmentServiceDep,
    paging: PagingDTO = Depends(),
    search_criteria: SearchCriteria = Depends(),
):
    entities = await service.get_paginated_departments(paging, search_criteria)
    return entities


@router.get(
    "/{id}",
    response_model=DataResponse[DepartmentOut],
    status_code=status.HTTP_200_OK,
)
async def find(id: int, uow: UowDep, service: DepartmentServiceDep):
    entity = await service.get_department_by_id(id)
    if not entity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy"
        )
    return DataResponse().success_response(entity)


@router.post(
    "/",
    response_model=DataResponse[DepartmentOut],
    status_code=status.HTTP_201_CREATED,
)
async def store(
    data: DepartmentIn,
    uow: UowDep,
    service: DepartmentServiceDep,
):
    entity = await service.create_department(data)
    return DataResponse().success_response(entity)

# Hỗ trợ cả endpoint không có trailing slash ("/departments")
router.add_api_route(
    "",
    paginate,
    methods=["GET"],
    response_model=Page[DepartmentOut],
    status_code=status.HTTP_200_OK,
)
router.add_api_route(
    "",
    store,
    methods=["POST"],
    response_model=DataResponse[DepartmentOut],
    status_code=status.HTTP_201_CREATED,
)


@router.put(
    "/{id}",
    response_model=DataResponse[DepartmentOut],
    status_code=status.HTTP_202_ACCEPTED,
)
async def update(
    id: int,
    data: DepartmentUpdate,
    uow: UowDep,
    service: DepartmentServiceDep,
):
    entity = await service.update_department(id, data)
    if not entity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy"
        )
    return DataResponse().success_response(entity)


@router.delete(
    "/{id}",
    response_model=DataResponse[DepartmentOut],
    status_code=status.HTTP_202_ACCEPTED,
)
async def destroy(id: int, uow: UowDep, service: DepartmentServiceDep):
    entity = await service.delete_department(id)
    if not entity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy"
        )
    return DataResponse().success_response(entity)
