from app.modules.field.domain.models import CollaborativeField
from app.modules.field_group.domain.models import FieldGroup
from fastapi import APIRouter, Depends, HTTPException, status
from app.modules.field.application.service import CollaborativeFieldService
from sqlalchemy.orm import selectinload
from app.modules.field.application import schemas as sche_collaborative_field

from cores.model.base_model import DataResponse
from cores.model.paging import Page, PagingDTO

router = APIRouter()


@router.get(
    "/",
    response_model=Page[sche_collaborative_field.CollaborativeFieldOut],
    status_code=status.HTTP_200_OK,
)
async def paginate(
    paging: PagingDTO = Depends(),
    search_criteria: sche_collaborative_field.SearchCriteria = Depends(),
    service: CollaborativeFieldService = Depends(),
):
    options = [
        selectinload(CollaborativeField.field_group).load_only(
            FieldGroup.id, FieldGroup.name
        )
    ]
    data = await service.handle_paginate(paging, search_criteria, options=options)
    return data


@router.get(
    "/{id}",
    response_model=DataResponse[sche_collaborative_field.CollaborativeFieldOut],
    status_code=status.HTTP_200_OK,
)
async def find(id: int, service: CollaborativeFieldService = Depends()):
    options = [
        selectinload(CollaborativeField.field_group).load_only(
            FieldGroup.id, FieldGroup.name
        )
    ]
    data = await service.find(id, options=options)
    if not data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy"
        )
    return DataResponse().success_response(data)


@router.post(
    "/",
    # response_model=DataResponse[sche_collaborative_field.CollaborativeFieldOut],
    status_code=status.HTTP_201_CREATED,
)
async def store(
    data: sche_collaborative_field.CollaborativeFieldIn,
    service: CollaborativeFieldService = Depends(),
):
    data = await service.create(data)
    return DataResponse().success_response(data)


@router.put(
    "/{id}",
    response_model=DataResponse[sche_collaborative_field.CollaborativeFieldOut],
    status_code=status.HTTP_202_ACCEPTED,
)
async def update(
    id: int,
    data: sche_collaborative_field.CollaborativeFieldUpdate,
    service: CollaborativeFieldService = Depends(),
):
    data = await service.update(id, data)
    return DataResponse().success_response(data)


@router.delete(
    "/{id}",
    # response_model=DataResponse[sche_collaborative_field.CollaborativeFieldOut],
    status_code=status.HTTP_202_ACCEPTED,
)
async def destroy(id: int, service: CollaborativeFieldService = Depends()):
    data = await service.delete(id)
    return DataResponse().success_response(data)
