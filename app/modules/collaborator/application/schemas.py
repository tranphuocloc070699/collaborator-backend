from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.modules.department.application.schemas import DepartmentBase


class CollaboratorBase(BaseModel):
    # authorized_person: int = Field(
    #     default=None,
    #     title='Người được ủy quyền'
    # )
    type_id: int | None = Field(default=None, title="Mã loại ctv")
    department_id: int | None = Field(default=None, title="Mã phòng ban")
    avatar: str | None = Field(default=None, title="Ảnh đại diện", max_length=255)
    title: str | None = Field(default=None, title="Danh xưng, học hàm, học vị", max_length=128)
    identification_card: str | None = Field(
        default=None, title="Căn cước công dân", max_length=30
    )
    tax: str | None = Field(default=None, title="Thuế", max_length=20)
    workplace: str | None = Field(default=None, title="Nơi cộng tác", max_length=128)
    full_name: str | None = Field(default=None, title="Họ và tên", max_length=100)
    gender: int | None = Field(
        default=None,
        title="Giới tính",
    )
    birth_day: date | None = Field(
        default=None,
        title="Ngày sinh",
    )
    resident: str | None = Field(default=None, title="Nơi ở hiện nay", max_length=255)
    phone: str | None = Field(default=None, title="Số điện thoại", max_length=50)
    email: str | None = Field(default=None, title="Email", max_length=128)
    other_social: str | None = Field(default=None, title="Mạng xã hội khác", max_length=255)
    address: str | None = Field(default=None, title="Địa chỉ", max_length=255)
    bank_branch: str | None = Field(default=None, title="Ngân hàng", max_length=255)
    bank_account: str | None = Field(default=None, title="Số tài khoản nh", max_length=255)
    interest: str | None = Field(default=None, title="Sở thích", max_length=255)
    pen_name: list[str] | None = Field(default=None, title="Tên bút danh")
    collaborator_department: str | None = Field(
        default=None, title="Phòng ban của CTV", max_length=255
    )
    collaborator_position: str | None = Field(
        default=None, title="Chức vụ của CTV", max_length=255
    )
    note: str | None = Field(
        default=None,
        title="Ghi chú",
    )

    model_config = ConfigDict(from_attributes=True)


class CollaboratorPaginationOut(CollaboratorBase):
    id: int
    # pro_id: int = Field(
    #     title='Mã profile',
    # )
    state: str | None = Field(default=None, title="Trạng thái CTV")
    is_active: bool = Field(title="Trạng thái hoạt động")
    proposer_id: int | None = Field(
        default=None,
        title="Mã profile của người đề xuất",
    )
    proposer_full_name: str | None = Field(
        default=None, title="Họ và tên người đề xuất", max_length=100
    )
    department: DepartmentBase | None = None
    fields: list["CollaborativeFieldOut"] = Field(default_factory=list)
    contents: list["CollaborativeContentOut"] = Field(default_factory=list)
    care_modes: list["CareModeOut"] = Field(default_factory=list)

    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None


class CareModeOut(BaseModel):
    id: int
    mode: str
    index: int

    model_config = ConfigDict(from_attributes=True)


class CollaborativeContentOut(BaseModel):
    id: int
    content: str

    model_config = ConfigDict(from_attributes=True)


class CollaborativeFieldOut(BaseModel):
    id: int
    field: str
    other_content: str | None = None

    model_config = ConfigDict(from_attributes=True)


class CollaboratorWithRelationship(CollaboratorPaginationOut):
    care_modes: list[CareModeOut] = Field(default_factory=list)
    contents: list[CollaborativeContentOut] = Field(default_factory=list)
    fields: list[CollaborativeFieldOut] = Field(default_factory=list)


class CollaboratorOut(CollaboratorPaginationOut):
    pass


class CollaboratorUpdate(CollaboratorBase):
    model_config = ConfigDict(from_attributes=True)


class DepartmentSearchCriteria(BaseModel):
    dep_name: str | None = None


class PositionSearchCriteria(BaseModel):
    pos_name: str | None = None


class SearchCriteria(BaseModel):
    full_name: str | None = None
    pen_name: str | None = None
    name_search: str | None = Field(default=None, title="Tìm kiếm theo tên hoặc bút danh")
    collaborator_department: str | None = None
    collaborator_position: str | None = None
    workplace: str | None = None  # ✅ THÊM MỚI - Nơi cộng tác
    type_id: int | None = None
    department_id: int | None = None
    # position_id: str | None
    is_propose: bool | None = None
    is_deletion_request: bool | None = None
    field_ids: str | None = Field(
        default=None, title="Danh sách id của lĩnh vực cộng tác"
    )
    fields: str | None = Field(
        default=None, title="Lĩnh vực cộng tác (search bằng text)"
    )
    collaborator_ids: str | None = Field(default=None, title="Danh sách id ctv")
    content_ids: str | None = Field(default=None, title="id của nội dung cộng tác")
    contents: str | None = Field(
        default=None, title="Nội dung cộng tác (search bằng text)"
    )
    care_mode_ids: str | None = Field(default=None, title="id của chế độ chăm sóc")
    care_modes: str | None = Field(
        default=None, title="Chế độ chăm sóc (search bằng text)"
    )
    field_group_id: int | None = Field(default=None, title="id nhóm lĩnh vực")


class FieldIn(BaseModel):
    id: int = Field(title="id của lĩnh vực cộng tác")
    other_content: str | None = Field(default=None, title="Nội dung khác")


class CollaborativeFieldInsert(BaseModel):
    fields: list[FieldIn]


class CollaborativeFieldRemove(BaseModel):
    field_ids: list[int] = Field(title="Danh sách id của lĩnh vực cộng tác")


class ContentIn(BaseModel):
    id: int = Field(title="id của nội dung cộng tác")
    other_content: str | None = Field(default=None, title="Nội dung khác")


class CollaborativeContentInsert(BaseModel):
    contents: list[ContentIn]


class CollaborativeContentRemove(BaseModel):
    content_ids: list[int] = Field(title="Danh sách id của nội dung cộng tác")


class CareModeIn(BaseModel):
    id: int = Field(title="id của nội dung cộng tác")
    other_content: str | None = Field(default=None, title="Nội dung khác")


class CareModeInsert(BaseModel):
    care_modes: list[CareModeIn]


class CareModeRemove(BaseModel):
    mode_ids: list[int] = Field(title="Danh sách id của chế độ chăm sóc")


class TransferOut(BaseModel):
    id: int
    collaborator_id: int
    type: str
    from_item: Any
    to_item: Any
    step_id: int
    next_step_id: int
    from_target_id: str
    to_target: Any
    before_state: str | None = None
    after_state: str

    model_config = ConfigDict(from_attributes=True)


# class CollaboratorIn(CollaboratorBase):
#     department_id: int | None = Field(
#         default=None,
#         title='Mã phòng ban'
#     )
#     collaborator_department: str = Field(
#         default=None,
#         title='Phòng ban của CTV',
#         max_length=255
#     )
#     collaborator_position: str = Field(
#         default=None,
#         title='Chức vụ của CTV',
#         max_length=255
#     )


class CollaboratorInWithExtraField(CollaboratorBase):
    editor: str | None = Field(
        default=None,
        title="Người đang xử lý",
    )
    secret: str | None = Field(
        default=None,
        title="Secret để xử lý nhanh trong mail",
    )
    state: str | None = Field(
        default=None,
        title="Trạng thái",
    )
    proposer_id: int | None = Field(default=None, title="Id người đề xuất")
    proposer_dep_id: list[int] | None = Field(
        default=None, title="Id người đề xuất"
    )
    proposer_full_name: str | None = Field(
        default=None,
        title="Tên người đề xuất",
    )
    reject_reason: str | None = Field(default=None, title="Lý do từ chối")
    # NOTE: Allow extra fields if needed in V2 via model_config
    # model_config = ConfigDict(extra='allow')


class CollaboratorWithRelationshipIn(CollaboratorBase):
    fields: list[FieldIn] = Field(default_factory=list)
    contents: list[ContentIn] = Field(default_factory=list)
    care_modes: list[CareModeIn] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True, extra="allow")


class CollaboratorReUpdate(CollaboratorWithRelationshipIn):
    pass


class CollaboratorReject(BaseModel):
    reject_reason: str | None = Field(default=None, title="Lý do từ chối")
    # class Config:
    #     extra = Extra.allow


class FastProcessIn(BaseModel):
    collaborator_id: int
    # token: str
    action: str
    # reject_reason: str | None = Field(
    #     default=None,
    #     title='Lý do từ chối'
    # )


class AssignFollower(BaseModel):
    pro_ids: list[int]
