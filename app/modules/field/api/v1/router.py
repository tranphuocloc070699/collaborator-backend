from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import selectinload

from app.infrastructure.unit_of_work import UowDep
from app.modules.field.application.schemas import (
    CollaborativeFieldIn,
    CollaborativeFieldOut,
    CollaborativeFieldUpdate,
    SearchCriteria,
)
from app.modules.field.domain.models import CollaborativeField
from app.modules.field_group.domain.models import FieldGroup
from cores.model.base_model import DataResponse
from cores.model.paging import Page, PagingDTO

router = APIRouter()


@router.get(
    "/",
    response_model=Page[CollaborativeFieldOut],
    status_code=status.HTTP_200_OK,
)
async def paginate(
    uow: UowDep,
    paging: PagingDTO = Depends(),
    search_criteria: SearchCriteria = Depends(),
):
    options = [
        selectinload(CollaborativeField.field_group).load_only(
            FieldGroup.id, FieldGroup.name
        )
    ]
    data = await uow.field_repository.handle_paginate(
        paging, search_criteria, options=options
    )
    return data


@router.get(
    "/{id}",
    response_model=DataResponse[CollaborativeFieldOut],
    status_code=status.HTTP_200_OK,
)
async def find(id: int, uow: UowDep):
    options = [
        selectinload(CollaborativeField.field_group).load_only(
            FieldGroup.id, FieldGroup.name
        )
    ]
    data = await uow.field_repository.find(id, options=options)
    if not data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy"
        )
    return DataResponse().success_response(data)


@router.post(
    "/",
    response_model=DataResponse[CollaborativeFieldOut],
    status_code=status.HTTP_201_CREATED,
)
async def store(
    data: CollaborativeFieldIn,
    uow: UowDep,
):
    entity = await uow.field_repository.create(data)
    await uow.session.refresh(entity, ["field_group"])
    return DataResponse().success_response(entity)


@router.put(
    "/{id}",
    response_model=DataResponse[CollaborativeFieldOut],
    status_code=status.HTTP_202_ACCEPTED,
)
async def update(
    id: int,
    data: CollaborativeFieldUpdate,
    uow: UowDep,
):
    data = await uow.field_repository.update_entity(id, data)
    return DataResponse().success_response(data)


@router.delete(
    "/{id}",
    response_model=DataResponse[CollaborativeFieldOut],
    status_code=status.HTTP_202_ACCEPTED,
)
async def destroy(id: int, uow: UowDep):
    try:
        entity = await uow.field_repository.delete_entity(id)
        await uow.commit()
        return DataResponse().success_response(entity)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy"
        )
