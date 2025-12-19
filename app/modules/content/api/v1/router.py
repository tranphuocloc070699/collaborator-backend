from fastapi import APIRouter, Depends, HTTPException, status

from app.infrastructure.unit_of_work import UowDep
from app.modules.content.application.schemas import (
    CollaborativeContentIn,
    CollaborativeContentOut,
    CollaborativeContentUpdate,
    SearchCriteria,
)
from cores.model.base_model import DataResponse
from cores.model.paging import Page, PagingDTO

router = APIRouter()


@router.get(
    "/",
    response_model=Page[CollaborativeContentOut],
    status_code=status.HTTP_200_OK,
)
async def paginate(
    uow: UowDep,
    paging: PagingDTO = Depends(),
    search_criteria: SearchCriteria = Depends(),
):
    options = []
    data = await uow.content_repository.handle_paginate(
        paging, search_criteria, options=options
    )
    return data


@router.get(
    "/{id}",
    response_model=DataResponse[CollaborativeContentOut],
    status_code=status.HTTP_200_OK,
)
async def find(id: int, uow: UowDep):
    options = []
    data = await uow.content_repository.find(id, options=options)
    if not data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy"
        )
    return DataResponse().success_response(data)


@router.post(
    "/",
    response_model=DataResponse[CollaborativeContentOut],
    status_code=status.HTTP_201_CREATED,
)
async def store(
    data: CollaborativeContentIn,
    uow: UowDep,
):
    entity = await uow.content_repository.create(data)
    await uow.session.refresh(entity)
    return DataResponse().success_response(entity)


@router.put(
    "/{id}",
    response_model=DataResponse[CollaborativeContentOut],
    status_code=status.HTTP_202_ACCEPTED,
)
async def update(
    id: int,
    data: CollaborativeContentUpdate,
    uow: UowDep,
):
    data = await uow.content_repository.update_entity(id, data)
    return DataResponse().success_response(data)


@router.delete(
    "/{id}",
    response_model=DataResponse[CollaborativeContentOut],
    status_code=status.HTTP_202_ACCEPTED,
)
async def destroy(id: int, uow: UowDep):
    try:
        entity = await uow.content_repository.delete_entity(id)
        await uow.commit()
        return DataResponse().success_response(entity)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy"
        )
