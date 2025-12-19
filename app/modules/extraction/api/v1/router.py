from typing import Any

from fastapi import APIRouter, Depends, status
from fastapi.responses import StreamingResponse
from app.modules.extraction.application.service import ExtractionService
from app.modules.extraction.application.schemas import SearchCriteria

router = APIRouter()


# @router.get('/{id}', status_code=status.HTTP_200_OK, response_model=DataResponse[PartyResponse])
# async def show(id: int, service: ExtractionService = Depends()):
#
#     data = await service.find(id)
#     return DataResponse().success_response(data)


@router.get(
    "/",
    status_code=status.HTTP_200_OK,
)
async def get_fields(
    exclude_fields: str | None = None, service: ExtractionService = Depends()
) -> Any:
    data = await service.get_fields(exclude_fields)
    return data


@router.get(
    "/field/{field_name}",
    status_code=status.HTTP_200_OK,
)
async def get_field_detail(
    field_name: str | None = None, service: ExtractionService = Depends()
) -> Any:
    data = await service.get_field_detail(field_name)
    return data


# models = ExtractionService().get_params()


@router.get(
    "/search",
    status_code=status.HTTP_200_OK,
)
async def search(
    params: SearchCriteria = Depends(), service: ExtractionService = Depends()
) -> Any:
    data = await service.search(params)
    return data


# @router.get(
#     '/history',
#     status_code=status.HTTP_200_OK,
# )
# async def get_history(
#     req: Request,
#     params: PaginationParams = Depends(),
#     service: ExtractionService = Depends()
# ) -> Any:
#
#     data = await service.get_history(req.state.current_user_id, params)
#     return data


# @router.get(
#     '/history/{id}',
#     status_code=status.HTTP_200_OK,
# )
# async def get_history_detail(
#     id: int,
#     req: Request,
#     service: ExtractionService = Depends()
# ) -> Any:
#
#     data = await service.get_history_detail(id, req.state.current_user_id)
#     return data


@router.get("/exportation", status_code=status.HTTP_200_OK)
async def export(
    attributes_to_export: str = """full_name,type_id,department_id,collaborator_position,fields,contents,care_modes,phone,email,address,bank_account,bank_branch,birth_day,interest,note,title,identification_card,tax,workplace,gender,other_social""",
    params: SearchCriteria = Depends(),
    service: ExtractionService = Depends(),
):
    output = await service.export(params, attributes_to_export)

    headers = {"Content-Disposition": 'attachment; filename="trich_xuat_du_lieu.xlsx"'}
    return StreamingResponse(iter([output.getvalue()]), headers=headers)
