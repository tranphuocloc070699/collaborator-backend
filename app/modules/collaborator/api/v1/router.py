from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi import Query

from app.depends.authorization import requires_permission

from app.dependencies import (
    CollaboratorCareModeServiceDep,
    CollaboratorContentServiceDep,
    CollaboratorFieldServiceDep,
    CollaboratorServiceDep,
    UowDep,
)
from app.depends.factory import Employee, create_employee
from app.modules.collaborator.application import schemas as sche_collaborator
from app.modules.collaborator.application.schemas import (
    AssignFollower,
    CareModeInsert,
    CareModeRemove,
    CollaborativeContentInsert,
    CollaborativeContentRemove,
    CollaborativeFieldInsert,
    CollaborativeFieldRemove,
    CollaboratorReject,
    CollaboratorReUpdate,
    CollaboratorUpdate,
    CollaboratorWithRelationshipIn,
    FastProcessIn,
)
from app.modules.collaborator.application.schemas import (
    SearchCriteria as CollaboratorSearchCriteria,
)
from app.modules.profile.application.schemas import (
    ProfileOut,
)
from app.modules.profile.application.schemas import (
    SearchCriteria as ProfileSearchCriteria,
)
from cores.model.base_model import DataResponse
from cores.model.paging import Page, PagingDTO

router = APIRouter()


# @router.get(
#     "/{collaborator_id}/transfer",
#     response_model=DataResponse[sche_collaborator.TransferOut],
#     status_code=status.HTTP_200_OK,
# )
# async def get_newest_by_collaborator_id(
#     collaborator_id: int,
#     service: TransferService = Depends(),
#     employee: Employee = Depends(create_employee),
# ):
#     data = await service.get_newest_by_collaborator(collaborator_id, employee)
#     if not data:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy"
#         )

#     return DataResponse().success_response(data=data)


@router.get(
    "/follower",
    status_code=status.HTTP_202_ACCEPTED,
    description="Lấy danh sách người theo dõi cùng phòng ban của trưởng phòng. Chỉ có thể xem khi có role là trưởng phòng",
)
async def paginate_followers(
    uow: UowDep,
    paging: PagingDTO = Depends(),
    search_criteria: ProfileSearchCriteria = Depends(),
) -> DataResponse:
    result = await uow.profile_repository.get_collaborator_followers(
        0, paging, search_criteria
    )

    # Convert Profile entities to ProfileOut schemas
    if result and hasattr(result, 'data') and result.data:
        result.data = [ProfileOut.from_domain(profile) for profile in result.data]
    elif isinstance(result, list):
        result = [ProfileOut.from_domain(profile) for profile in result]

    return DataResponse().success_response(data=result)


@router.get(
    "/{collaborator_id}/follower",
    status_code=status.HTTP_200_OK,
    description="Lấy danh sách followers của một collaborator cụ thể",
)
async def get_collaborator_followers(
    collaborator_id: int,
    uow: UowDep,
    paging: PagingDTO = Depends(),
    search_criteria: ProfileSearchCriteria = Depends(),
) -> DataResponse:
    result = await uow.profile_repository.get_collaborator_followers(
        collaborator_id, paging, search_criteria
    )

    # Convert Profile entities to ProfileOut schemas
    if result and hasattr(result, 'data') and result.data:
        result.data = [ProfileOut.from_domain(profile) for profile in result.data]
    elif isinstance(result, list):
        result = [ProfileOut.from_domain(profile) for profile in result]

    return DataResponse().success_response(data=result)


@router.get(
    "/",
    status_code=status.HTTP_200_OK,
    response_model=Page[sche_collaborator.CollaboratorPaginationOut],
)
async def paginate_collaborators(
    service: CollaboratorServiceDep,
    paging: PagingDTO = Depends(),
    search_criteria: CollaboratorSearchCriteria = Depends(),
) -> Page[sche_collaborator.CollaboratorPaginationOut]:
    data = await service.handle_paginate(paging, search_criteria)
    return data


@router.get(
    "/{id}",
    response_model=DataResponse[sche_collaborator.CollaboratorWithRelationship],
    status_code=status.HTTP_200_OK,
)
async def find(
    id: int,
    service: CollaboratorServiceDep,
) -> DataResponse[sche_collaborator.CollaboratorWithRelationship]:
    data = await service.handle_find(id)
    if not data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy"
        )
    return DataResponse().success_response(data=data)


@router.post(
    "/",
    response_model=DataResponse[sche_collaborator.CollaboratorWithRelationship],
    status_code=status.HTTP_201_CREATED,
    description="Tạo hồ sơ CTV chuyên gia",
)
async def create_collaborator(
    data: CollaboratorWithRelationshipIn,
    service: CollaboratorServiceDep,
    _perm: None = Depends(requires_permission("collaborator.create")),
) -> DataResponse[sche_collaborator.CollaboratorWithRelationship]:
    try:
        result = await service.propose_and_send_noti(data)
        return DataResponse().success_response(result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch(
    "/{collaborator_id}",
    status_code=status.HTTP_202_ACCEPTED,
    description="Duyệt đề xuất làm CTV chuyên gia",
)
async def approve(
    collaborator_id: int,
    service: CollaboratorServiceDep,
) -> DataResponse:
    # service = service
    # collaborator_with_relationships = await valid_collaborator_id_with_relationships(collaborator_id, db)

    # Duyệt
    collaborator = await service.approve_and_send_noti(collaborator_id)

    # # Gửi mail sau khi duyệt
    # email_data = await service.generate_email_data_after_approve(employee, collaborator)
    # await NotifierClient().push_notify('collaborator', email_data.email_to, email_data.subject, content=email_data.html_content, content_type='html')

    return DataResponse().success_response(collaborator)


@router.patch(
    "/{collaborator_id}/deactivation",
    status_code=status.HTTP_201_CREATED,
    description="Hủy kích hoạt hồ sơ CTV",
)
async def deactive(
    collaborator_id: int,
    service: CollaboratorServiceDep,
    _perm: None = Depends(requires_permission("collaborator.state.deactivate")),
) -> DataResponse:
    data = await service.deactive(collaborator_id)
    return DataResponse().success_response(data=data)


@router.patch(
    "/{collaborator_id}/activation",
    status_code=status.HTTP_201_CREATED,
    description="Kích hoạt hồ sơ CTV",
)
async def active(
    collaborator_id: int,
    service: CollaboratorServiceDep,
    _perm: None = Depends(requires_permission("collaborator.state.activate")),
) -> DataResponse:
    data = await service.active(collaborator_id)
    return DataResponse().success_response(data=data)


@router.put(
    "/{id}/re-update",
    # response_model=DataResponse[sche_collaborator.CollaboratorOut],
    status_code=status.HTTP_202_ACCEPTED,
    description="Yêu cầu chỉnh sửa khi hồ sơ đã hoàn tất",
)
async def reupdate(
    id: int,
    data: CollaboratorReUpdate,
    service: CollaboratorServiceDep,
    _perm: None = Depends(requires_permission("collaborator.reupdate.request")),
) -> DataResponse:
    service = service

    # yêu cầu chỉnh sửa
    # collaborator_with_relationships = await valid_collaborator_id_with_relationships(id, db)
    data = await service.reupdate(id, data)

    return DataResponse().success_response(data=data)


@router.put(
    "/{id}/reject",
    # response_model=DataResponse[sche_collaborator.CollaboratorOut],
    status_code=status.HTTP_202_ACCEPTED,
    description="Từ chối duyệt, trả hồ sơ về bước trước đó",
)
async def reject(
    id: int,
    data: CollaboratorReject,
    service: CollaboratorServiceDep,
) -> DataResponse:
    service = service
    # collaborator_with_relationships = await valid_collaborator_id_with_relationships(id, db)
    # Từ chối
    collaborator = await service.reject(id, data.reject_reason or "")

    # # Gửi mail cho ng đề xuất sau khi từ chối
    # email_data = await service.generate_email_data_after_reject(employee, collaborator)
    # await NotifierClient().push_notify('collaborator', email_data.email_to, email_data.subject,
    #                                    content=email_data.html_content, content_type='html')

    return DataResponse().success_response(collaborator)


@router.put(
    "/{id}",
    # response_model=DataResponse[sche_collaborator.CollaboratorOut],
    status_code=status.HTTP_202_ACCEPTED,
    description="Cập nhật thông tin CTV chuyên gia",
)
async def update(
    id: int,
    data: CollaboratorUpdate,
    service: CollaboratorServiceDep,
) -> DataResponse:
    data = await service.update_collaborator(id, data)
    return DataResponse().success_response(data=data)


@router.delete(
    "/{id}",
    # response_model=DataResponse[sche_collaborator.CollaboratorOut],
    status_code=status.HTTP_202_ACCEPTED,
    description="yêu cầu xóa khi hs đã kích hoạt",
)
async def delete(
    id: int,
    service: CollaboratorServiceDep,
    _perm: None = Depends(requires_permission("collaborator.delete.request")),
) -> DataResponse:
    service = service

    # Yêu cầu xóa
    data = await service.handle_delete(id)

    return DataResponse().success_response(data=data)


@router.delete(
    "/{id}/approval",
    # response_model=DataResponse[sche_collaborator.CollaboratorOut],
    status_code=status.HTTP_202_ACCEPTED,
    description="Duyệt yêu cầu xóa khi hs đã kích hoạt",
)
async def approve_delete(
    id: int,
    service: CollaboratorServiceDep,
) -> DataResponse:
    # service = service
    # collaborator = await valid_collaborator_id(id, db)

    # Duyệt yêu cầu xóa
    data = await service.approve_delete(id)

    # # Gửi mail sau khi duyệt yêu cầu xóa
    # email_data = await service.generate_email_data_after_request_delete(employee, collaborator)
    # await NotifierClient().push_notify('collaborator', email_data.email_to, email_data.subject, content=email_data.html_content, content_type='html')
    return DataResponse().success_response(data=data)


@router.post(
    "/{collaborator_id}/fields",
    status_code=status.HTTP_202_ACCEPTED,
    description="Gán 1 hoặc nhiều lĩnh vực cộng tác vào hồ sơ CTV",
)
async def add_fields_to_collaborator(
    collaborator_id: int,
    service: CollaboratorServiceDep,
    data: CollaborativeFieldInsert,
) -> DataResponse:
    await service.add_fields_to_collaborator(collaborator_id, data)
    return DataResponse().success_response(data=None)


@router.delete(
    "/{collaborator_id}/fields",
    status_code=status.HTTP_202_ACCEPTED,
    description="Gỡ bỏ 1 hoặc nhiều lĩnh vực cộng tác vào hồ sơ CTV",
)
async def remove_fields_from_collaborator(
    collaborator_id: int,
    service: CollaboratorServiceDep,
    data: CollaborativeFieldRemove,
) -> DataResponse:
    await service.remove_fields_from_collaborator(collaborator_id, data)
    return DataResponse().success_response(data=None)


@router.post(
    "/{collaborator_id}/contents",
    status_code=status.HTTP_202_ACCEPTED,
    description="Gán 1 hoặc nhiều nội dung cộng tác vào hồ sơ CTV",
)
async def add_contents_to_collaborator(
    collaborator_id: int,
    service: CollaboratorServiceDep,
    data: CollaborativeContentInsert,
) -> DataResponse:
    await service.add_contents_to_collaborator(collaborator_id, data)
    return DataResponse().success_response(data=None)


@router.delete(
    "/{collaborator_id}/contents",
    status_code=status.HTTP_202_ACCEPTED,
    description="Gỡ bỏ 1 hoặc nhiều nội dung cộng tác vào hồ sơ CTV",
)
async def remove_contents_from_collaborator(
    collaborator_id: int,
    service: CollaboratorServiceDep,
    data: CollaborativeContentRemove,
) -> DataResponse:
    await service.remove_contents_from_collaborator(collaborator_id, data)
    return DataResponse().success_response(data=None)


@router.post(
    "/{collaborator_id}/care-mode",
    status_code=status.HTTP_202_ACCEPTED,
    description="Gán 1 hoặc nhiều chế độ chăm sóc vào hồ sơ CTV",
)
async def add_care_modes_to_collaborator(
    collaborator_id: int,
    service: CollaboratorServiceDep,
    data: CareModeInsert,
) -> DataResponse:
    await service.add_care_modes_to_collaborator(collaborator_id, data)
    return DataResponse().success_response(data=None)


@router.delete(
    "/{collaborator_id}/care-mode",
    status_code=status.HTTP_202_ACCEPTED,
    description="Gỡ bỏ 1 hoặc nhiều chế độ chăm sóc vào hồ sơ CTV",
)
async def remove_care_mode_from_collaborator(
    collaborator_id: int,
    service: CollaboratorServiceDep,
    data: CareModeRemove,
) -> DataResponse:
    await service.remove_care_modes_from_collaborator(collaborator_id, data)
    return DataResponse().success_response(data=None)


@router.post(
    "/fast-process/{collaborator_id}",
    status_code=status.HTTP_202_ACCEPTED,
    description="Xử lý hs ctv nhanh trong mail",
)
async def handle_fast_process(
    service: CollaboratorServiceDep,
    collaborator_id: int,
    action: str = Query(...),
) -> DataResponse:
    # Gộp path param và query param vào schema đầu vào để tránh lệch nguồn dữ liệu
    # Ưu tiên path param cho collaborator_id như hợp đồng URL
    from app.modules.collaborator.application.schemas import FastProcessIn

    # FastAPI không bind tự động path param vào BaseModel trong Depends trong mọi tình huống,
    # nên chủ động tạo input để tránh sai số khi chạy test suite lớn.
    input_data = FastProcessIn(collaborator_id=collaborator_id, action=action)
    collaborator = await service.handle_fast_process(input_data)

    return DataResponse().success_response(collaborator)


@router.post(
    "/{collaborator_id}/assign-follower",
    status_code=status.HTTP_202_ACCEPTED,
)
async def assign_follower(
    collaborator_id: int,
    data: AssignFollower,
    service: CollaboratorServiceDep,
) -> DataResponse:
    result = await service.assign_follower(collaborator_id, data.pro_ids)

    return DataResponse().success_response(result)


@router.post(
    "/import",
    status_code=status.HTTP_202_ACCEPTED,
    description="Gán người theo dõi đối với cấp trưởng phòng/ban",
)
async def import_collaborators(
    start_row: int, end_row: int, service: CollaboratorServiceDep
) -> DataResponse:
    result = await service.import_collaborators(start_row=start_row, end_row=end_row)

    return DataResponse().success_response(result)


@router.post(
    "/import2",
    status_code=status.HTTP_202_ACCEPTED,
)
async def import_collaborators2(
    start_row: int,
    end_row: int,
    service: CollaboratorServiceDep,
    file: UploadFile = File(...),
) -> DataResponse:
    result = await service.import_collaborators2(
        file.file.read(), start_row=start_row, end_row=end_row
    )

    return DataResponse().success_response(result)


# @router.get(
#     "/test/email-template",
#     # response_model=DataResponse[sche_collaborator.CollaboratorWithRelationship],
#     status_code=status.HTTP_200_OK,
#     response_class=HTMLResponse,
# )
# async def test(service: CollaboratorRepositoryDep, db=Depends(get_db)):
#     collaborator_with_relationships = await service.find_with_relationships(1)
#     html_content = await get_email_template(
#         db,
#         "Anh Nguyễn Văn Lợi đã đề xuất ông/bà Nguyễn Văn A trở thành Cộng tác viên Chuyên gia của báo Tuổi Trẻ. Đề nghị anh Phan Nghệ Đô xem xét",
#         collaborator_with_relationships,
#         ["reject", "approve"],
#         "213",
#         receiver_text="Phan Nghệ Đô",
#     )

#     return html_content
