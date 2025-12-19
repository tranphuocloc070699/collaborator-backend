from fastapi import APIRouter, Depends, HTTPException, status

from app.infrastructure.unit_of_work import UowDep
from app.modules.collaborator_type.application.schemas import (
    CollaboratorTypeIn,
    CollaboratorTypeOut,
    CollaboratorTypeUpdate,
    SearchCriteria,
)
from cores.model.base_model import DataResponse
from cores.model.paging import Page, PagingDTO

router = APIRouter()


@router.get(
    "/",
    response_model=Page[CollaboratorTypeOut],
    status_code=status.HTTP_200_OK,
)
async def paginate(
    uow: UowDep,
    paging: PagingDTO = Depends(),
    search_criteria: SearchCriteria = Depends(),
):
    data = await uow.collaborator_type_repository.handle_paginate(
        paging, search_criteria
    )
    return data


@router.get(
    "/{id}",
    response_model=DataResponse[CollaboratorTypeOut],
    status_code=status.HTTP_200_OK,
)
async def find(id: int, uow: UowDep):
    data = await uow.collaborator_type_repository.find(id)
    if not data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy"
        )
    return DataResponse().success_response(data)


@router.post(
    "/",
    response_model=DataResponse[CollaboratorTypeOut],
    status_code=status.HTTP_201_CREATED,
)
async def store(
    data: CollaboratorTypeIn,
    uow: UowDep,
):
    entity = await uow.collaborator_type_repository.create(data)
    return DataResponse().success_response(entity)


@router.put(
    "/{id}",
    response_model=DataResponse[CollaboratorTypeOut],
    status_code=status.HTTP_202_ACCEPTED,
)
async def update(
    id: int,
    data: CollaboratorTypeUpdate,
    uow: UowDep,
):
    data = await uow.collaborator_type_repository.update_entity(id, data)
    return DataResponse().success_response(data)


@router.delete(
    "/{id}",
    response_model=DataResponse[CollaboratorTypeOut],
    status_code=status.HTTP_202_ACCEPTED,
)
async def destroy(id: int, uow: UowDep):
    try:
        entity = await uow.collaborator_type_repository.delete_entity(id)
        await uow.commit()
        return DataResponse().success_response(entity)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy"
        )
