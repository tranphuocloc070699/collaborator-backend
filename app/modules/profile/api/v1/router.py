from fastapi import APIRouter, Depends, status
from app.modules.position.application.service import PositionService
from app.modules.position.application.schemas import PositionBase, SearchCriteria

from cores.component.sqlalchemy import get_db
from cores.model.paging import Page, PagingDTO

router = APIRouter()


@router.get("/", response_model=Page[PositionBase], status_code=status.HTTP_200_OK)
async def paginate(
    paging: PagingDTO = Depends(),
    search_criteria: SearchCriteria = Depends(),
    db=Depends(get_db),
):
    data = await PositionService().paginate(
        db, paging, search_criteria, with_trash=True
    )
    return data
