from fastapi import APIRouter, Depends, HTTPException, status

from app.infrastructure.unit_of_work import UowDep
from app.modules.care_mode.application.schemas import (
    CareModeIn,
    CareModeOut,
    CareModeUpdate,
    SearchCriteria,
)
from cores.model.base_model import DataResponse
from cores.model.paging import Page, PagingDTO

router = APIRouter()


@router.get("/", response_model=Page[CareModeOut], status_code=status.HTTP_200_OK)
async def paginate(
    uow: UowDep,
    paging: PagingDTO = Depends(),
    search_criteria: SearchCriteria = Depends(),
):
    options = []
    # Thêm sắp xếp mặc định theo ID
    if not hasattr(paging, "sort_by"):
        paging.sort_by = "id"
        paging.order = "asc"
    data = await uow.care_mode_repository.handle_paginate(
        paging, search_criteria, options=options
    )
    return data


@router.get(
    "/{id}", response_model=DataResponse[CareModeOut], status_code=status.HTTP_200_OK
)
async def find(id: int, uow: UowDep):
    data = await uow.care_mode_repository.find(id)
    if not data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy"
        )
    return DataResponse().success_response(data)


@router.post(
    "/", response_model=DataResponse[CareModeOut], status_code=status.HTTP_201_CREATED
)
async def store(data: CareModeIn, uow: UowDep):
    max_index = await uow.care_mode_repository.record_max_value("index")

    if max_index is not None:
        data.index = max_index + 1
    else:
        data.index = 0

    entity = await uow.care_mode_repository.create(data)
    await uow.session.refresh(entity)
    return DataResponse().success_response(entity)


@router.put(
    "/{id}",
    response_model=DataResponse[CareModeOut],
    status_code=status.HTTP_202_ACCEPTED,
)
async def update(id: int, data: CareModeUpdate, uow: UowDep):
    data = await uow.care_mode_repository.update_entity(id, data)
    return DataResponse().success_response(data)


@router.delete(
    "/{id}",
    response_model=DataResponse[CareModeOut],
    status_code=status.HTTP_202_ACCEPTED,
)
async def destroy(id: int, uow: UowDep):
    try:
        entity = await uow.care_mode_repository.delete_entity(id)
        await uow.commit()
        return DataResponse().success_response(entity)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy"
        )
