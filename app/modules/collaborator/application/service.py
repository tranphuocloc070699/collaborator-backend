from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Any, Optional
import os

import pandas as pd
from decouple import config
from fastapi import HTTPException, status
from cores.logger.logging import ApiLogger

# from fastapi.encoders import jsonable_encoder as json_encoder  # Replaced with Pydantic v2 model_dump()
from sqlalchemy import String, and_, cast, extract, or_, select, text
from sqlalchemy.orm import selectinload
from sqlalchemy.sql import delete

from app.db_models import (
    AssociationCareMode,
    AssociationContent,
    AssociationField,
    Collaborator,
    CollaboratorFollower,
)
from app.depends.factory import AnyOne, BanBienTap, Employee, TrinhThiLe, TruongPhong, Workflow
from app.infrastructure.unit_of_work import UnitOfWork
from app.modules.authorization.application.adapter import (
    CollaboratorAuthorizationAdapter,
)
from app.modules.authorization.application.policies import (
    CollaboratorPolicy,
    DepartmentPolicy,
    WorkflowPolicy,
)
from app.modules.care_mode.application.service import CareModeService
from app.modules.collaborator.application.collaborator_association_service import (
    CollaboratorCareModeService,
    CollaboratorContentService,
    CollaboratorFieldService,
)
from app.modules.collaborator.application.schemas import (
    CareModeIn,
    CollaboratorInWithExtraField,
    CollaboratorOut,
    CollaboratorUpdate,
    CollaboratorWithRelationshipIn,
    ContentIn,
    FastProcessIn,
    FieldIn,
    SearchCriteria,
    CollaborativeFieldInsert,
    CollaborativeFieldRemove,
    CollaborativeContentInsert,
    CollaborativeContentRemove,
    CareModeInsert,
    CareModeRemove,
)
from app.modules.collaborator.application.schemas import (
    CareModeIn as CollaboratorCareModeIn,
)
from app.modules.collaborator.infrastructure.repository import CollaboratorRepository
from app.modules.collaborator_type.application.service import CollaboratorTypeService
from app.modules.content.application.schemas import CollaborativeContentIn
from app.modules.content.application.service import ContentService
from app.modules.department.application.service import DepartmentService
from app.modules.department.domain.models import Department
from app.modules.transfer.domain.models import Transfer
from app.modules.field.application.schemas import CollaborativeFieldIn
from app.modules.field.application.service import (
    FieldService as CollaborativeFieldService,
)
from app.modules.profile.domain.models import Profile
from app.send_mail_helper import (
    get_data_for_send_email,
    get_email_template,
    get_gender_text_attribute,
)
from app.shared.enums.collaborator_enum import CollaboratorEnum, EventEnum, WorkflowEnum
from app.utils import clean_str_to_import, format_date, get_binascii
from app.utils.db_utils import (
    build_complex_department_search,
    build_department_position_search,
    build_json_search_condition,
)
from cores.model.paging import Page

# from utils import clean_str_to_import, format_date, get_gender_text_attribute, format_date_import_excel
# from utils import get_email_template, get_binascii


class DictToObject:
    def __init__(self, **kwargs: Any) -> None:
        for key, value in kwargs.items():
            if isinstance(value, dict):
                setattr(self, key, DictToObject(**value))
            else:
                setattr(self, key, value)


def list_of_dicts_to_objects(list_of_dicts: list[dict[str, Any]]) -> list[DictToObject]:
    list_of_objects = []
    for dictionary in list_of_dicts:
        obj = DictToObject(**dictionary)
        list_of_objects.append(obj)
    return list_of_objects


@dataclass
class EmailData:
    html_content: str
    subject: str
    email_to: list[int]


class CollaboratorService:
    """Lớp dịch vụ xử lý logic, tương tác với database"""

    def __init__(
        self,
        uow: UnitOfWork,
        employee: Employee | None = None,
        *,
        collaborator_policy: CollaboratorPolicy | None = None,
        workflow_policy: WorkflowPolicy | None = None,
        department_policy: DepartmentPolicy | None = None,
        authz_adapter: CollaboratorAuthorizationAdapter | None = None,
    ) -> None:
        # Wire dependencies from UnitOfWork
        print(f"DEBUG: UoW type: {type(uow)}, has session: {hasattr(uow, 'session')}")
        self.uow = uow
        # Note: session will be available when UoW is used as context manager
        if authz_adapter is None:
            raise ValueError("CollaboratorService requires CollaboratorAuthorizationAdapter")

        self.authz_adapter = authz_adapter
        # Backward-compat: keep legacy Employee reference for existing logic
        self.employee = authz_adapter.employee
        self._collaborator_policy = authz_adapter.policies.collaborator
        self._workflow_policy = authz_adapter.policies.workflow
        self._department_policy = authz_adapter.policies.department
        self._workflow = authz_adapter.workflow
        self._profile_id = authz_adapter.context.profile_id
        self._department_ids = authz_adapter.department_ids
        self._head_department_id = authz_adapter.head_department_id
        self._role_codes = authz_adapter.role_codes

        # Repositories - lazy loaded when UoW context is active
        # self.col_repo will be accessed via property

        # Services
        from app.modules.transfer.application.service import TransferService

        self.transfer_service = TransferService(uow)

        # Association services (use the same UoW/transaction)
        self.col_field_service = CollaboratorFieldService(uow)
        self.col_content_service = CollaboratorContentService(uow)
        self.col_caremode_service = CollaboratorCareModeService(uow)

        # Initialize validator and notification service
        self.validator = self._Validator(uow)

        # noti_service will be mocked in tests
        self.noti_service = None

    @property
    def collaborator_policy(self) -> CollaboratorPolicy | None:
        return self._collaborator_policy

    @property
    def workflow_policy(self) -> WorkflowPolicy | None:
        return self._workflow_policy

    @property
    def department_policy(self) -> DepartmentPolicy | None:
        return self._department_policy

    @property
    def col_repo(self) -> CollaboratorRepository:
        """Lazy load collaborator repository when UoW context is active."""
        return self.uow.collaborator_repository

    # Lightweight validator using UoW's repositories
    class _Validator:
        def __init__(self, _uow: UnitOfWork):
            self.uow = _uow

        async def valid_department_id(self, department_id: int) -> Department:
            print(f"DEBUG: Looking for department with id: {department_id}")
            dep = await self.uow.department_repository.get(department_id)
            if not dep:
                print(f"DEBUG: Department not found for id: {department_id}")
                raise HTTPException(
                    status.HTTP_404_NOT_FOUND,
                    detail=f"Không tìm thấy phòng ban với id {department_id}",
                )
            print(f"DEBUG: Department found: {dep}")
            return dep

        async def valid_collaborator_type_id(self, id: int) -> Any:
            print(f"DEBUG: Looking for collaborator type with id: {id}")
            col_type = await self.uow.collaborator_type_repository.get(id)
            if not col_type:
                print(f"DEBUG: Collaborator type not found for id: {id}")
                raise HTTPException(
                    status.HTTP_404_NOT_FOUND, detail="Không tìm thấy loại CTV"
                )
            print(f"DEBUG: Collaborator type found: {col_type}")
            return col_type

        async def valid_collaborator_id(self, id: int) -> Collaborator:
            collaborator = await self.uow.collaborator_repository.get(id)
            if not collaborator:
                raise HTTPException(
                    status.HTTP_404_NOT_FOUND, detail="Không tìm thấy CTV"
                )
            return collaborator

        async def valid_collaborator_id_with_relationships(
            self, id: int
        ) -> Collaborator:
            collaborator = (
                await self.uow.collaborator_repository.find_with_relationships(id)
            )
            if not collaborator:
                raise HTTPException(
                    status.HTTP_404_NOT_FOUND, detail="Không tìm thấy CTV"
                )
            return collaborator

    async def handle_find(self, id: int) -> Collaborator | None:
        collaborator_with_relationships = (
            await self.validator.valid_collaborator_id_with_relationships(id)
        )
        follower_ids = self._extract_follower_profile_ids(collaborator_with_relationships)
        await self._ensure_can_view_detail(collaborator_with_relationships, follower_ids)
        await self.add_check_action_fields(collaborator_with_relationships)
        # collaborator_with_relationships.current_role = self.employee.__class__.__name__
        return collaborator_with_relationships

    def _collaborator_to_dict(self, collaborator: Collaborator) -> dict[str, Any]:
        """Convert SQLAlchemy Collaborator model to dictionary"""
        if not collaborator:
            return {}

        # Convert SQLAlchemy model to dict, handling datetime and date objects
        result = {}
        for column in collaborator.__table__.columns:
            value = getattr(collaborator, column.name)
            if isinstance(value, (datetime, date)):
                result[column.name] = value.isoformat() if value else None
            else:
                result[column.name] = value
        return result

    async def propose(
        self, data: CollaboratorWithRelationshipIn, with_commit: bool = True
    ) -> dict[str, Any]:
        # if hasattr('proposer_dep_ids'):
        #     data.proposer_dep_id = self.employee.proposer_dep_ids
        # collaborator with extra field
        print(
            f"DEBUG: Starting propose with department_id: {data.department_id}, type_id: {data.type_id}"
        )

        try:
            if data.department_id or data.department_id == 0:
                print(f"DEBUG: Validating department_id: {data.department_id}")
                await self.validator.valid_department_id(data.department_id)
                print("DEBUG: Department validation passed")

            if data.type_id or data.type_id == 0:
                print(f"DEBUG: Validating type_id: {data.type_id}")
                await self.validator.valid_collaborator_type_id(data.type_id)
                print("DEBUG: Type validation passed")
        except Exception as e:
            print(f"DEBUG: Validation error: {str(e)}")
            raise

        # Auto duyệt hồ sơ khi chị Lệ tạo đề xuất
        if isinstance(self.employee, TrinhThiLe):
            workflow = Workflow(
                step_id=WorkflowEnum.STEP_ID_BBT,
                next_step_id=None,
                to_target=WorkflowEnum.TARGET_BTT,
                after_state=WorkflowEnum.STATE_BBT_APPROVED,
                editor=WorkflowEnum.BBT_EDITOR,
            )
            self.employee.workflow = workflow
        collaborator_data = self.build_collaborator_with_extra_field(data)

        collaborator_data.department_id = await self.employee.get_proposed_dep_id(
            data.department_id
        )
        collaborator = await self.col_repo.insert(collaborator_data, with_commit=False)
        # Insert fields, contents, care_mode into collaborator
        await self.insert_collaborator_relationships(
            collaborator.id, data.fields, data.contents, data.care_modes
        )

        # Khi người tạo đề xuất là user thường thì mặc định gán người đề xuất là người phụ trách chuyên gia
        if isinstance(self.employee, AnyOne):
            follower = CollaboratorFollower(
                collaborator_id=collaborator.id,
                profile_id=self.employee.current_profile.id,
            )
            # Sử dụng cùng session hiện hữu để tránh đổi session giữa chừng
            self.uow.session.add(follower)
            await self.uow.session.flush()

        collaborator = await self.col_repo.find_with_relationships(collaborator.id)

        collaborator_encoded = (
            self._collaborator_to_dict(collaborator) if collaborator else None
        )

        data_transfer = {
            "collaborator_id": collaborator.id,
            "type": "collaborator",
            "from_item": collaborator_encoded,
            "to_item": collaborator_encoded,
            "step_id": self.employee.workflow.step_id,
            "next_step_id": self.employee.workflow.next_step_id,
            "from_target_id": self.employee.pro_id,
            "to_target": self.employee.workflow.to_target,
            "before_state": None,
            "after_state": WorkflowEnum.STATE_NEW,
        }

        from app.modules.transfer.domain.models import Transfer

        transfer_obj = Transfer(**data_transfer)
        await self.transfer_service.create(data_transfer, with_commit=False)

        if with_commit == True:
            # Commit ngay trên session hiện tại để tránh giữ khóa lâu, đảm bảo dữ liệu
            # có thể được thấy bởi các session khác (ví dụ trong test fixtures)
            await self.uow.session.commit()

        return collaborator

    def build_collaborator_with_extra_field(
        self, data: dict[str, Any], dep_id: int | None = None
    ) -> dict[str, Any]:
        collaborator_data = CollaboratorInWithExtraField(
            **data if isinstance(data, dict) else data.dict()
        )
        collaborator_data.editor = self.employee.workflow.editor
        collaborator_data.state = self.employee.workflow.after_state
        collaborator_data.proposer_id = self.employee.pro_id
        # Thêm secret cho việc xử lý nhanh trong mail
        self.employee.secret = get_binascii()
        collaborator_data.secret = self.employee.secret

        if dep_id:
            collaborator_data.department_id = dep_id
        # collaborator_data.proposer_dep_id = self.employee.proposer_dep_ids
        # collaborator_data.proposer_full_name = self.employee.full_name
        return collaborator_data

    async def propose_and_send_noti(
        self, data: CollaboratorWithRelationshipIn, with_commit: bool = True
    ) -> dict[str, Any]:
        print(f"DEBUG: propose_and_send_noti called with data: {data}")
        try:
            collaborator = await self.propose(data, with_commit)
            print(f"DEBUG: propose returned: {collaborator}")

            event = EventEnum.PROPOSE_NEW_PROFILE.value

            if isinstance(self.employee, TrinhThiLe) or isinstance(
                self.employee, BanBienTap
            ):
                event = EventEnum.EDITORIAL_BOARD_APPROVAL.value

            # Đảm bảo collaborator không None
            if collaborator is None:
                print("DEBUG: collaborator is None, raising exception")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Không thể tạo cộng tác viên",
                )

            print(f"DEBUG: About to send notification with event: {event}")
            await self.send_noti(event, collaborator)

            # Load lại collaborator với đầy đủ relationships để serialize
            collaborator_with_relationships = (
                await self.col_repo.find_with_relationships(collaborator.id)
            )
            print(
                f"DEBUG: Returning collaborator with relationships: {collaborator_with_relationships}"
            )
            return collaborator_with_relationships
        except Exception as e:
            from cores.logger.logging import ApiLogger
            import traceback
            tb = traceback.format_exc()
            ApiLogger.error("propose_and_send_noti failed", extra={
                "error": str(e),
                "type": type(e).__name__,
                "traceback": tb,
            })
            raise

    async def clone_object(
        self, obj: Collaborator, data: dict[str, Any] | None = None
    ) -> Collaborator:
        # Clone the object
        cls = type(obj)
        cloned_obj = cls(
            **{col.name: getattr(obj, col.name) for col in cls.__table__.columns}
        )
        if data is not None:
            for k, v in data.items():
                setattr(cloned_obj, k, v)
        delattr(cloned_obj, "id")
        self.uow.session.add(cloned_obj)
        return cloned_obj

    async def clone_object_with_relationships(
        self, obj: Collaborator, relation_keys: list[str] | None = None
    ) -> Collaborator:
        from copy import deepcopy

        obj_data = deepcopy(obj.__dict__)
        del obj_data["id"]
        del obj_data["_sa_instance_state"]
        for attr, value in obj_data.items():
            # if attr not in relation_keys and isinstance(self.employee, value, list):
            if isinstance(self.employee, value, list) and attr in relation_keys:
                cloned_relationships = []
                for related_obj in value:
                    cloned_related_obj = await self.clone_object_with_relationships(
                        related_obj
                    )
                    cloned_relationships.append(cloned_related_obj)
                obj_data[attr] = cloned_relationships

        # if attr not in relation_keys:
        cloned_obj = type(obj)(**obj_data)
        self.uow.session.add(cloned_obj)
        await self.uow.session.flush()
        return cloned_obj

    async def reupdate(
        self, id: int, data: CollaboratorWithRelationshipIn
    ) -> dict[str, Any]:
        """Yêu cầu edit lại hồ sơ ctv"""
        collaborator = await self.col_repo.find_with_relationships(id)
        if not collaborator:
            raise HTTPException(
                status.HTTP_404_NOT_FOUND, detail="Không tìm thấy CTV"
            )
        self._ensure_collaborator_policy_permission(
            action="reupdate", collaborator=collaborator
        )
        await self._ensure_can_reupdate(collaborator)

        # clone 1 hồ sơ khác
        collaborator_cloner = await self.clone_object(
            collaborator, {"parent_id": collaborator.id}
        )
        await self.uow.session.flush()

        for follower in collaborator.followers:
            association = CollaboratorFollower(
                collaborator_id=collaborator_cloner.id,
                profile_id=follower.id,
            )
            self.uow.session.add(association)

        # Insert các relationships. Nếu data có trong input thì lấy data từ đó, nếu không thì clone data gốc
        data_fields = data.fields if data.fields else collaborator.fields
        data_contents = data.contents if data.contents else collaborator.contents
        data_care_modes = (
            data.care_modes if data.care_modes else collaborator.care_modes
        )

        await self.insert_collaborator_relationships(
            collaborator_cloner.id, data_fields, data_contents, data_care_modes
        )

        # Update data với các thông tin liên quan đến workflow
        dep_id = await self.employee.get_proposed_dep_id(data.department_id)
        update_data_clone = self.build_collaborator_with_extra_field(data, dep_id)
        await self.col_repo.update(
            collaborator_cloner.id, update_data_clone
        )
        await self.uow.session.flush()

        collaborator_with_relationships = await self.create_transfer(
            collaborator_cloner.id
        )

        # Commit ngay trên session hiện tại để tránh thay đổi session
        await self.uow.session.commit()

        # Gửi mail cho ng đề xuất sau khi yêu cầu chỉnh sửa
        # Lấy lại collaborator object để gửi notification
        collaborator_for_noti = await self.col_repo.find_with_relationships(collaborator_cloner.id)
        await self.send_noti(
            EventEnum.PROPOSE_EDIT_PROFILE.value, collaborator_for_noti
        )
        return collaborator_with_relationships

    async def insert_collaborator_relationships(
        self,
        collaborator_id: int,
        data_fields: list[Any],
        data_contents: list[Any],
        data_care_modes: list[Any],
    ) -> None:
        await self.col_field_service.handle_insert(
            collaborator_id, data_fields, commit=False
        )
        await self.col_content_service.handle_insert(
            collaborator_id, data_contents, commit=False
        )
        await self.col_caremode_service.handle_insert(
            collaborator_id, data_care_modes, commit=False
        )

    async def reject(
        self, id: int, reason: str, secret: str | None = None
    ) -> dict[str, Any]:
        collaborator = await self.validator.valid_collaborator_id_with_relationships(id)

        newest_transfer = await self.transfer_service.get_newest_by_collaborator_id(id)
        proposer_transfer = await self.transfer_service.get_by_collaborator(
            collaborator
        )

        # Xử lý trường hợp proposer_transfer là None
        if proposer_transfer is None:
            # Sử dụng helper method để convert SQLAlchemy model thành dict
            data = self._collaborator_to_dict(collaborator) if collaborator else {}
            # Thêm các key cần thiết cho relationships nếu chưa có
            data["fields"] = []
            data["contents"] = []
            data["care_modes"] = []
        else:
            data = proposer_transfer.to_item
            # Đảm bảo data luôn có các key cần thiết
            if "fields" not in data:
                data["fields"] = []
            if "contents" not in data:
                data["contents"] = []
            if "care_modes" not in data:
                data["care_modes"] = []

        # Chỉ check permission khi có proposer_transfer
        if proposer_transfer is not None:
            reject_step_id = self.employee.workflow.step_id
            policy_can_reject = self._workflow_policy_can(
                "reject", reject_step_id, use_secret=bool(secret)
            )
            if policy_can_reject is False:
                raise HTTPException(
                    status.HTTP_403_FORBIDDEN, detail="Không có quyền thực hiện!"
                )
            await self._ensure_can_reject(
                collaborator, newest_transfer, proposer_transfer, secret=secret
            )
            self._sync_workflow_policy(
                action="reject",
                step_id=reject_step_id,
                employee_allowed=True,
                collaborator_id=collaborator.id,
                use_secret=bool(secret),
            )

        collaborator_data = CollaboratorInWithExtraField(**data)
        collaborator_data.reject_reason = reason
        collaborator_data.state = WorkflowEnum.STATE_REJECTED
        # Xóa secret sau khi từ chối
        collaborator_data.secret = None

        await self.col_repo.update(
            collaborator.id, collaborator_data.model_dump(exclude_unset=True)
        )

        # Reload object từ database sau khi update để đảm bảo có instrumentation
        collaborator = await self.col_repo.find_with_relationships(collaborator.id)

        await self.insert_collaborator_relationships(
            collaborator.id,
            list_of_dicts_to_objects(data["fields"]),
            list_of_dicts_to_objects(data["contents"]),
            list_of_dicts_to_objects(data["care_modes"]),
        )
        await self.uow.session.flush()

        # Sau khi reject, cần reset workflow về step đầu tiên để người đề xuất có thể propose lại
        # Tạo một employee AnyOne tạm thời để có workflow đúng cho việc tạo transfer
        from app.depends.factory import AnyOne, Workflow

        # Tạo workflow cho AnyOne (người đề xuất) để reset về step 1
        temp_workflow = Workflow(
            step_id=WorkflowEnum.STEP_ID_ANY_ONE,
            next_step_id=WorkflowEnum.STEP_ID_TRUONG_PHONG,
            to_target=WorkflowEnum.TARGET_TRUONG_PHONG,
            after_state=WorkflowEnum.STATE_NEW,
            editor=WorkflowEnum.OTHER_EDITOR,
        )

        # Backup employee hiện tại
        original_employee = self.employee

        # Tạm thời thay đổi employee để có workflow đúng
        temp_employee = AnyOne(
            current_profile=original_employee.current_profile,
            workflow=temp_workflow,
            uow=self.uow,
            head_dep_id=original_employee.head_dep_id,
            dep_ids_of_current_user=original_employee.dep_ids_of_current_user,
            token=original_employee.token,
        )
        temp_employee.from_item = original_employee.from_item
        temp_employee.before_state = WorkflowEnum.STATE_REJECTED

        # Thay đổi employee tạm thời
        self.employee = temp_employee

        collaborator_with_relationships = await self.create_transfer(collaborator.id)

        # Khôi phục employee ban đầu
        self.employee = original_employee

        await self.uow.session.commit()
        # Gửi mail cho ng đề xuất sau khi từ chối
        await self.send_noti(EventEnum.REJECT_PROFILE.value, collaborator)
        return collaborator_with_relationships

    async def create_transfer(self, collaborator_id: int) -> dict[str, Any]:
        # options = [
        #     selectinload(Collaborator.association_care_modes).options(
        #         selectinload(AssociationCareMode.care_mode).load_only(CareMode.mode)),
        #     selectinload(Collaborator.association_fields).options(selectinload(AssociationField.field)
        #                                                           .load_only(CollaborativeField.field).options(selectinload(CollaborativeField.field_group).load_only('name'))),
        #     selectinload(Collaborator.association_contents).options(selectinload(
        #         AssociationContent.content).load_only(CollaborativeContent.content)),
        #     selectinload(Collaborator.department),
        #     # selectinload(Collaborator.position)
        # ]
        collaborator = await self.col_repo.find_with_relationships(collaborator_id)
        collaborator_encoded = (
            self._collaborator_to_dict(collaborator) if collaborator else None
        )
        data_transfer = {
            "collaborator_id": collaborator_id,
            "type": "collaborator",
            "from_item": self.employee.from_item,
            "to_item": collaborator_encoded,
            "step_id": self.employee.workflow.step_id,
            "next_step_id": self.employee.workflow.next_step_id,
            "from_target_id": self.employee.pro_id,
            "to_target": self.employee.workflow.to_target,
            "before_state": self.employee.before_state,
            "after_state": self.employee.workflow.after_state,
        }

        await self.transfer_service.create(data_transfer, with_commit=False)
        # Return collaborator as dict để có thể serialize
        return self._collaborator_to_dict(collaborator) if collaborator else None

    async def update_collaborator(
        self, id: int, data: CollaboratorUpdate
    ) -> dict[str, Any]:
        collaborator = await self.validator.valid_collaborator_id(id)
        if data.type_id:
            await self.validator.valid_collaborator_type_id(data.type_id)

        # Mismatch logging trước khi enforce policy (parity với các thao tác association)
        can_update_policy = True
        if self.collaborator_policy:
            can_update_policy = self.collaborator_policy.can_update_draft(
                collaborator, expected_editor=self.employee.workflow.editor
            )
        can_update_emp = await self._can_update(collaborator)
        if can_update_emp and not can_update_policy:
            ApiLogger.warning(
                "CollaboratorPolicy denies update while legacy Employee allows",
                extra={
                    "collaborator_id": getattr(collaborator, "id", None),
                    "profile_id": getattr(self.employee, "pro_id", None),
                },
            )

        # Enforce policy
        self._ensure_collaborator_policy_permission(
            action="update", collaborator=collaborator
        )
        await self._ensure_can_update(collaborator)
        # if data.department_id is None:
        #     delattr(data, 'department_id')

        # Khi chị Lệ hoặc Ban Biên Tập đổi phòng ban của chuyên gia , gửi mail thông báo cho trưởng phòng / trưởng ban mới.
        if (
            data.department_id is not None
            and data.department_id != collaborator.department_id
        ) and (
            isinstance(self.employee, TrinhThiLe)
            or isinstance(self.employee, BanBienTap)
        ):
            # Logging parity cho nhánh đổi phòng ban
            if can_update_emp and not can_update_policy:
                ApiLogger.warning(
                    "CollaboratorPolicy denies update (department change) while legacy Employee allows",
                    extra={
                        "collaborator_id": getattr(collaborator, "id", None),
                        "profile_id": getattr(self.employee, "pro_id", None),
                        "new_department_id": data.department_id,
                        "old_department_id": collaborator.department_id,
                    },
                )

            await self.col_repo.update(id, data)
            await self.uow.commit()  # Commit để đảm bảo thay đổi được lưu
            self.uow.session.expire_all()  # Clear session cache
            collaborator = await self.col_repo.find_with_relationships(id)
            await self.uow.session.execute(
                delete(CollaboratorFollower)
                .where(CollaboratorFollower.collaborator_id == id)
                .execution_options(synchronize_session="fetch")
            )
            await self.uow.session.commit()
            await self.send_noti(
                EventEnum.CHANGE_PROFILE_DEPARTMENT.value, collaborator
            )
        else:
            if data.department_id is None:
                delattr(data, "department_id")
            await self.col_repo.update(id, data)
            await self.uow.commit()  # Commit để đảm bảo thay đổi được lưu
            self.uow.session.expire_all()  # Clear session cache
            collaborator = await self.col_repo.find_with_relationships(id)

        # Convert sang schema để serialize được
        return CollaboratorOut.model_validate(collaborator)

    async def approve(
        self,
        collaborator_id: int,
        with_commit: bool = True,
        with_noti: bool = True,
        secret: str | None = None,
    ) -> bool:
        """Duyệt đề xuất làm CTV chuyên gia"""
        collaborator_with_relationships = await self.col_repo.find_with_relationships(
            collaborator_id
        )
        if not collaborator_with_relationships:
            raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Không tìm thấy CTV")
        approve_step_id = self.employee.workflow.step_id
        policy_can_approve = self._workflow_policy_can(
            "approve", approve_step_id, use_secret=bool(secret)
        )
        if policy_can_approve is False:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN, detail="Không có quyền thực hiện!"
            )
        await self._ensure_can_approve(
            collaborator_with_relationships, secret=secret
        )
        self._sync_workflow_policy(
            action="approve",
            step_id=approve_step_id,
            employee_allowed=True,
            collaborator_id=collaborator_with_relationships.id,
            use_secret=bool(secret),
        )
        self.employee.secret = get_binascii()
        update_data = {
            "state": self.employee.workflow.after_state,
            "secret": self.employee.secret,
        }
        await self.col_repo.update(
            collaborator_with_relationships.id, update_data
        )

        if self.employee.workflow.step_id == WorkflowEnum.STEP_ID_BBT:
            # Mục ngày cộng tác lấy tại thời gian Ban Biên Tập duyệt
            update_data["cooperation_date"] = datetime.now().date()
            # Nếu là bản clone và đang ở bước cần bbt duyệt thì copy data từ clone vào bản chính và xóa bản clone
            if collaborator_with_relationships.parent_id is not None:
                parent_data = CollaboratorInWithExtraField(
                    **collaborator_with_relationships.__dict__
                )
                await self.insert_collaborator_relationships(
                    collaborator_with_relationships.parent_id,
                    collaborator_with_relationships.fields,
                    collaborator_with_relationships.contents,
                    collaborator_with_relationships.care_modes,
                )
                await self.col_repo.update(
                    collaborator_with_relationships.parent_id,
                    parent_data,
                )
                await self.col_repo.delete(collaborator_with_relationships.id)
                # create clone transfer
                await self.create_transfer(collaborator_with_relationships.id)
            else:
                # create parent transfer
                await self.create_transfer(collaborator_with_relationships.id)
        else:
            collaborator_with_relationships = await self.create_transfer(
                collaborator_with_relationships.id
            )
        await self.uow.session.flush()
        if with_commit == True:
            await self.uow.session.commit()

        return collaborator_with_relationships

    async def approve_and_send_noti(
        self,
        collaborator_id: int,
        with_commit: bool = True,
        with_noti: bool = True,
        secret: str | None = None,
    ) -> dict[str, Any]:
        # # Gửi mail sau khi duyệt
        await self.approve(collaborator_id, with_commit, with_noti, secret)
        # Lấy collaborator object sau khi approve
        collaborator = await self.validator.valid_collaborator_id_with_relationships(
            collaborator_id
        )
        event = (
            EventEnum.EDITORIAL_BOARD_APPROVAL.value
            if collaborator.state == "DONE"
            else EventEnum.PROPOSE_NEW_PROFILE.value
        )
        await self.send_noti(event, collaborator)
        return self._collaborator_to_dict(collaborator)

    async def handle_paginate(self, paging, search_criteria):
        """Xử lý phân trang với logic phân quyền theo role"""
        from sqlalchemy.orm import selectinload

        # Định nghĩa options để load relationships
        options = [
            selectinload(Collaborator.type),
            selectinload(Collaborator.proposer),
            selectinload(Collaborator.followers),
            selectinload(Collaborator.department),
            selectinload(Collaborator.fields),
            selectinload(Collaborator.contents),
            selectinload(Collaborator.care_modes),
        ]

        has_filter = False
        if search_criteria:
            has_filter = any(
                getattr(search_criteria, field, None) is not None
                for field in search_criteria.model_fields.keys()
            )

        role_filter = lambda query: self._apply_role_scope_filter(
            query, has_search=has_filter
        )

        class CustomCollaboratorRepository(CollaboratorRepository):
            def __init__(self, session, role_filter_fn):
                super().__init__(session)
                self._role_filter = role_filter_fn

            async def handle_paginate(
                self, paging, search_criteria: SearchCriteria, options=None
            ):
                if options is None:
                    options = []

                base_query = select(self.model).options(*options)
                base_query = self._role_filter(base_query)

                if search_criteria:
                    base_query = super().apply_filter(
                        base_query, **search_criteria.model_dump(exclude_none=True)
                    )

                base_query = base_query.where(Collaborator.deleted_at == None)

                if options:
                    base_query = base_query.options(*options)

                query = self.apply_pagination(paging, base_query)
                query = self.apply_sorting(paging, query)

                entities = await self.execute_pagination_query(
                    paging, base_query, query
                )
                return Page.create(entities, paging)

        custom_repo = CustomCollaboratorRepository(self.uow.session, role_filter)
        return await custom_repo.handle_paginate(paging, search_criteria, options)

    async def get_receiver_ids_by_current_step_id(
        self,
        current_step_id: int,
        collaborator: Collaborator,
        is_change_dep: bool = False,
    ) -> list[int]:
        q = select(Profile.user_id, Profile.full_name, Profile.gender).select_from(Profile)
        # Tạo điều kiện tìm kiếm department tương thích với cả MySQL và SQLite
        q_tp_sql = build_department_position_search(
            self.uow.session,
            collaborator.department_id,
            WorkflowEnum.TARGET_TRUONG_PHONG_IDENTIFIER
        )
        q_tp_condition = text(q_tp_sql).execution_options(autocommit=False)

        dep_names = [
            "Phòng Tổ chức - Hành chính",
            "Tổ Tư liệu thư viện",
            "Phòng Kinh doanh tiếp thị",
            "Liên Chi đoàn Báo Tuổi Trẻ",
        ]
        # Sử dụng utility function để tạo điều kiện tương thích với cả MySQL và SQLite
        dep_name_conditions = build_complex_department_search(self.uow.session, dep_names)

        # Tạo điều kiện tìm kiếm position tương thích
        position_condition = build_json_search_condition(
            self.uow.session,
            'pro_dep_pos',
            'Phó phòng',
            '$[*].position.name'
        )

        # Tạo điều kiện q_ttl sử dụng text() với string SQL đã được build
        q_ttl_sql = f"""(
            ({dep_name_conditions}) AND {position_condition} AND profile.full_name like '%trịnh thị lệ%'
        ) OR profile.full_name like '%trần thị mỹ duyên%' 
          OR profile.full_name like '%nguyễn thanh nhã%' 
          OR profile.full_name like '%vũ nhật minh%'"""
        q_ttl_condition = text(q_ttl_sql)
        # q_ttl = f'''(
        #         JSON_SEARCH(pro_dep_pos,
        #         'one',
        #         '{dep_name}',
        #         NULL,
        #         '$[*].department_name') IS NOT NULL
        #         or JSON_SEARCH(pro_dep_pos,
        #         'one',
        #         '{dep_name}',
        #         NULL,
        #         '$[*].parent.name') IS NOT NULL
        #         or JSON_SEARCH(pro_dep_pos,
        #         'one',
        #         '{dep_name}',
        #         NULL,
        #         '$[*].parent.parent.name') IS NOT NULL)
        #             and JSON_SEARCH(pro_dep_pos,
        #         'one',
        #         'Phó phòng',
        #         NULL,
        #         '$[*].position.pos_name') IS NOT NULL
        #         and profile.full_name like '%trịnh thị lệ%'
        #             '''
        dep_name = "Ban Biên tập"
        # Sử dụng utility function để tạo điều kiện tương thích với cả MySQL và SQLite
        dep_search_condition = build_complex_department_search(self.uow.session, [dep_name])
        position_search_condition = build_json_search_condition(
            self.uow.session,
            'pro_dep_pos',
            'Phó Tổng Biên tập',
            '$[*].position.name'
        )

        # Tạo điều kiện q_xuantoan sử dụng text() với string SQL đã được build
        q_xuantoan_sql = f"{dep_search_condition} AND {position_search_condition} AND profile.full_name like '%trần xuân toàn%'"
        q_xuantoan_condition = text(q_xuantoan_sql)
        if is_change_dep == True:
            q = q.where(q_tp_condition)
        elif current_step_id is not None:
            if current_step_id == WorkflowEnum.STEP_ID_TRUONG_PHONG:
                q = q.where(q_tp_condition)
            elif current_step_id == WorkflowEnum.STEP_ID_TRINH_THI_LE:
                q = q.where(q_ttl_condition)
            elif current_step_id == WorkflowEnum.STEP_ID_BBT:
                q = q.join(Profile.departments).where(
                    Department.id == collaborator.department_id
                )
            elif current_step_id == WorkflowEnum.STEP_ID_ANY_ONE:
                q = q.where(Profile.id == collaborator.proposer_id)

        # nếu bbt  duyệt hs thì gửi noti đến các cấp trước
        else:
            # Tạo điều kiện follower và q_or sử dụng text() với string SQL đã được build
            follower_sql = f"profile.id in (select profile_id from collaborator_follower where collaborator_id = {collaborator.id})"
            q_or_sql = f"({q_tp_sql}) OR ({q_ttl_sql}) OR ({q_xuantoan_sql}) OR ({follower_sql})"
            q_or_condition = text(q_or_sql)
            q = q.where(q_or_condition)
        try:
            results = (await self.uow.session.execute(q)).all()
            user_ids = []
            receivers = []
            genders = []
            for item in results:
                user_ids.append(item.user_id)
                receivers.append(item.full_name)
                genders.append(item.gender)
            return user_ids, receivers, genders
        except Exception as e:
            # Trả về danh sách rỗng thay vì crash
            return [], [], []

    async def send_noti(
        self, type: str, collaborator: Collaborator, url: str | None = None
    ) -> None:
        user_ids, receivers, genders = await self.get_receiver_ids_by_current_step_id(
            self.employee.workflow.next_step_id, collaborator
        )
        receiver = (user_ids, receivers, genders)
        # debug_logger.debug(receiver)
        subject, html_content, receiver_ids = await get_data_for_send_email(
            self.uow.session, type, collaborator, receiver, self.employee
        )

        email_data = EmailData(html_content, subject, receiver_ids)

        # Create NotificationRequest object
        from cores.repository.rpc.noti import NotificationRequest

        notification_request = NotificationRequest(
            service_management_id="collaborator",
            table_management_id="collaborator",
            to_list_user_id=email_data.email_to,
            subject=email_data.subject,
            content=email_data.html_content,
            content_type="html",
        )

        await self.noti_service.push_notify(notification_request)

    # async def get_data_for_send_email(self, type, collaborator):
    #     subject_tag = '[Cộng tác viên chuyên gia]'
    #     subject = ''
    #     html_content = ''
    #     receiver = await self.get_receiver_ids_by_current_step_id(self.employee.workflow.next_step_id, collaborator)
    #     gender_text = get_gender_text_attribute(receiver[2][0])

    #     receiver_text = f"{gender_text} {receiver[1][0]}"
    #     match type:
    #         case EventEnum.PROPOSE_NEW_PROFILE.value:
    #             # nếu bbt tạo đề xuất thì k cần gửi mail
    #             # if isinstance(self.employee, BanBienTap) == True:
    #                 # return
    #             proposer = f"{get_gender_text_attribute(collaborator.followers[0].gender)} {collaborator.followers[0].full_name}"

    #             subject = f"{subject_tag} {proposer} đã đề xuất ông/bà {collaborator.full_name} trở thành cộng tác viên chuyên gia của báo Tuổi Trẻ."
    #             content = f"{proposer} đã đề xuất ông/bà {collaborator.full_name} trở thành cộng tác viên chuyên gia của báo Tuổi Trẻ. Đề nghị {receiver_text} xem xét"
    #             html_content = await get_email_template(self.db, content, collaborator, ['reject', 'approve'], self.employee.secret, receiver_text=receiver_text)

    #         case EventEnum.PROPOSE_EDIT_PROFILE.value:
    #             proposer = f"{get_gender_text_attribute(collaborator.followers[0].gender)} {collaborator.followers[0].full_name}"
    #             subject = f"{subject_tag} {proposer} đã đề xuất chỉnh sửa thông tin của chuyên gia {collaborator.full_name}."
    #             content = f""
    #             html_content = await get_email_template(self.db, content, collaborator, ['approve'], self.employee.secret, receiver_text=receiver_text)

    #         case EventEnum.PROPOSE_END_COLLABORATION.value:
    #             proposer = f"{get_gender_text_attribute(collaborator.followers[0].gender)} {collaborator.followers[0].full_name}"
    #             subject = f"{subject_tag} {proposer} đã đề xuất ngừng hợp tác với chuyên gia {collaborator.full_name}."
    #             content = f"{proposer} đã đề xuất ngừng hợp tác với chuyên gia {collaborator.full_name}. Đề nghị {receiver_text} xem xét."
    #             html_content = await get_email_template(self.db, content, collaborator, ['reject', 'approve'], self.employee.secret, receiver_text=receiver_text)

    #         # case EventEnum.SUCCESSFUL_IMPORT.value:
    #         #     subject = f"{subject_tag} Danh sách hồ sơ chuyên gia vừa được thêm vào phòng ban."
    #         #     content = f"Vừa có danh sách hồ sơ chuyên gia được đề thêm vào phòng ban của {gender_text}. Đề nghị {gender_text} xem xét phân công người phụ trách để chăm sóc chuyên gia."
    #         #     html_content = await get_email_template(self.db, content, collaborator, ['list'], self.employee.secret, custom_url=url, receiver_text=receiver_text)

    #         case EventEnum.EDITORIAL_BOARD_APPROVAL.value:
    #             subject = f"{subject_tag} Ban Biên Tập vừa duyệt hồ sơ của chuyên gia {collaborator.full_name}."
    #             content = f""
    #             html_content = await get_email_template(self.db, content, collaborator, [], self.employee.secret, receiver_text=None)

    #         case EventEnum.EDITORIAL_BOARD_APPROVAL_END.value:
    #             subject = f"{subject_tag} Ban Biên Tập vừa duyệt đề xuất ngừng hợp tác với chuyên gia {collaborator.full_name}."
    #             content = f""
    #             html_content = await get_email_template(self.db, content, collaborator, [], self.employee.secret, receiver_text=None)

    #         case EventEnum.CHANGE_PROFILE_DEPARTMENT.value:
    #             subject = f"{subject_tag} Hố sơ của chuyên gia {collaborator.full_name} vừa được thêm vào phòng ban."
    #             content = f""
    #             receiver = await self.get_receiver_ids_by_current_step_id(self.employee.workflow.next_step_id, collaborator, True)
    #             gender_text = get_gender_text_attribute(receiver[2][0])
    #             receiver_text = f"{gender_text} {receiver[1][0]}"
    #             html_content = await get_email_template(self.db, content, collaborator, [], self.employee.secret, receiver_text=receiver_text)

    #         case EventEnum.ASSIGN_CARETAKER.value:
    #             subject = f"{subject_tag} Thông báo phụ trách để chăm sóc chuyên gia."
    #             content = f""
    #             html_content = await get_email_template(self.db, content, collaborator, [], self.employee.secret, receiver_text=receiver_text)

    #         case EventEnum.REJECT_PROFILE.value:
    #             subject = f"{subject_tag} Thông báo kết quả duyệt hồ sơ của chuyên gia {collaborator.full_name}"
    #             content = f"Hồ sơ của chuyên gia {collaborator.full_name} đã bị từ chối. Lý do: {collaborator.reject_reason}"
    #             html_content = await get_email_template(self.db, content, collaborator, [], self.employee.secret, receiver_text=receiver_text)
    #     return subject,html_content,receiver

    async def handle_delete(self, id: int) -> dict[str, Any]:
        collaborator = await self.validator.valid_collaborator_id_with_relationships(id)
        """yêu cầu xóa khi hs đã kích hoạt"""

        policy_can_execute = None
        policy_can_request = None
        if self.collaborator_policy:
            policy_can_execute = self.collaborator_policy.can_execute_delete()
            policy_can_request = self.collaborator_policy.can_request_delete()
            if not (policy_can_execute or policy_can_request):
                raise HTTPException(
                    status.HTTP_403_FORBIDDEN,
                    detail="Không có quyền thực hiện!",
                )

        can_execute_directly = bool(policy_can_execute)
        if policy_can_execute is None:
            can_execute_directly = isinstance(
                self.employee, (TrinhThiLe, BanBienTap)
            )

        if can_execute_directly:
            if not await self._can_delete(collaborator):
                raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Không có quyền xóa trực tiếp!")
            await self.col_repo.delete(collaborator.id)
            return {"id": collaborator.id, "message": "Hồ sơ đã được xóa"}

        if self.collaborator_policy:
            self._ensure_collaborator_policy_permission(
                action="delete_request", collaborator=collaborator
            )

        await self._ensure_can_delete(collaborator)
        if self.employee.deletion_step_id is None:
            await self.col_repo.delete(collaborator.id)
            return {"id": collaborator.id, "message": "Hồ sơ đã được xóa"}

        self.employee.secret = get_binascii()
        await self.col_repo.update(
            collaborator.id,
            {
                "secret": self.employee.secret,
                "deletion_step_id": self.employee.deletion_step_id,
            },
        )

        await self.uow.session.commit()
        await self.send_noti(EventEnum.PROPOSE_END_COLLABORATION.value, collaborator)
        return {"id": collaborator.id, "message": "Yêu cầu xóa đã được gửi"}

    async def handle_stop(self, id: int) -> dict[str, Any]:
        await self.col_repo.update(
            id, {"state": WorkflowEnum.STATE_STOPPED}, with_commit=False
        )

    async def approve_delete(
        self, id: int, secret: str | None = None
    ) -> dict[str, Any]:
        """Duyệt yêu cầu xóa khi hs đã kích hoạt"""
        # collaborator = await valid_collaborator_id(id)
        collaborator = await self.validator.valid_collaborator_id_with_relationships(id)
        approve_delete_step = (
            getattr(collaborator, "deletion_step_id", None)
            or self.employee.workflow.step_id
        )
        policy_can_approve_delete = self._workflow_policy_can(
            "approve_delete", approve_delete_step, use_secret=bool(secret)
        )
        if policy_can_approve_delete is False:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN, detail="Không có quyền thực hiện!"
            )
        await self._ensure_can_approve_delete(collaborator, secret=secret)
        self._sync_workflow_policy(
            action="approve_delete",
            step_id=approve_delete_step,
            employee_allowed=True,
            collaborator_id=collaborator.id,
            use_secret=bool(secret),
        )

        event = EventEnum.PROPOSE_END_COLLABORATION.value

        if self.employee.deletion_step_id is None:
            await self.col_repo.delete(collaborator.id, with_commit=False)
            event = EventEnum.EDITORIAL_BOARD_APPROVAL_END.value
        self.employee.secret = get_binascii()
        await self.col_repo.update(
            collaborator.id,
            {
                "deletion_step_id": self.employee.deletion_step_id,
                "secret": self.employee.secret,
            },
            with_commit=False,
        )

        await self.uow.session.commit()

        # Gửi mail sau khi duyệt yêu cầu xóa
        await self.send_noti(event, collaborator)

        return True

    async def deactive(self, collaborator_id: int) -> dict[str, Any]:
        collaborator = await self.validator.valid_collaborator_id(collaborator_id)
        self._ensure_collaborator_policy_permission(
            action="deactivate", collaborator=collaborator
        )
        return await self.col_repo.update(collaborator.id, {"is_active": False})

    async def active(self, collaborator_id: int) -> dict[str, Any]:
        collaborator = await self.validator.valid_collaborator_id(collaborator_id)
        self._ensure_collaborator_policy_permission(
            action="activate", collaborator=collaborator
        )

        return await self.col_repo.update(collaborator.id, {"is_active": True})

    async def handle_paginate_old(
        self, paging: dict[str, Any], params: SearchCriteria | None = None
    ) -> dict[str, Any]:
        # Định nghĩa options để load relationships như trong CollaboratorQueryBuilder
        from app.modules.care_mode.domain.models import CareMode
        from app.modules.collaborator_type.domain.models import CollaboratorType
        from app.modules.content.domain.models import CollaborativeContent
        from app.modules.department.domain.models import Department
        from app.modules.field.domain.models import CollaborativeField
        from app.modules.profile.domain.models import Profile

        options = [
            selectinload(Collaborator.type).load_only(CollaboratorType.type),
            selectinload(Collaborator.followers).load_only(
                Profile.id, Profile.full_name
            ),
            selectinload(Collaborator.department).load_only(
                Department.name, Department.pro_id
            ),
            selectinload(Collaborator.fields).load_only(CollaborativeField.field),
            selectinload(Collaborator.contents).load_only(CollaborativeContent.content),
            selectinload(Collaborator.care_modes).load_only(CareMode.mode),
        ]

        # Sử dụng repository method thay vì function paginate trực tiếp
        data = await self.col_repo.handle_paginate(paging, params, options=options)

        for item in data.data:
            item.clone = await self.add_check_action_fields(item)

        return data

    async def add_check_action_fields(self, item: Collaborator) -> Collaborator:
        approve_step_id = self.employee.workflow.step_id
        can_action_emp = await self._can_approve(item)
        item.can_action = bool(can_action_emp)
        policy_can_action = self._sync_workflow_policy(
            action="approve",
            step_id=approve_step_id,
            employee_allowed=item.can_action,
            collaborator_id=getattr(item, "id", None),
        )
        if policy_can_action is False:
            item.can_action = False

        can_update_emp = await self._can_update(item)
        if self.collaborator_policy:
            can_update_policy = self.collaborator_policy.can_update_draft(
                item, expected_editor=self.employee.workflow.editor
            )
            if can_update_emp and not can_update_policy:
                ApiLogger.warning(
                    "CollaboratorPolicy denies update while legacy Employee allows",
                    extra={
                        "collaborator_id": getattr(item, "id", None),
                        "profile_id": getattr(self.employee, "pro_id", None),
                    },
                )
            item.can_edit = bool(can_update_emp) and can_update_policy
        else:
            item.can_edit = bool(can_update_emp)

        can_delete_emp = await self._can_delete(item)
        if self.collaborator_policy:
            can_request_delete = self.collaborator_policy.can_request_delete()
            if can_delete_emp and not can_request_delete:
                ApiLogger.warning(
                    "CollaboratorPolicy denies delete-request while legacy Employee allows",
                    extra={
                        "collaborator_id": getattr(item, "id", None),
                        "profile_id": getattr(self.employee, "pro_id", None),
                    },
                )
            item.can_delete = bool(can_delete_emp) and can_request_delete
        else:
            item.can_delete = bool(can_delete_emp)

        can_approve_delete_emp = await self._can_approve_delete(item)
        item.can_approve_delete = bool(can_approve_delete_emp)
        deletion_step_id = getattr(item, "deletion_step_id", None) or approve_step_id
        policy_can_approve_delete = self._sync_workflow_policy(
            action="approve_delete",
            step_id=deletion_step_id,
            employee_allowed=item.can_approve_delete,
            collaborator_id=getattr(item, "id", None),
        )
        if policy_can_approve_delete is False:
            item.can_approve_delete = False
        item.request_type = WorkflowEnum.REQUEST_TYPE_PROPOSE

        can_reupdate = False
        can_deactive = False
        clone_can_action = False
        clone_can_edit = False

        clone = await self.get_newest_clone(item)
        if clone is None:
            if await self._can_reupdate(item):
                can_reupdate = True
        else:
            item.request_type = WorkflowEnum.REQUEST_TYPE_EDIT
            clone_can_action_emp = await self._can_approve(clone)
            clone_can_action = bool(clone_can_action_emp)
            policy_clone_can_action = self._sync_workflow_policy(
                action="approve",
                step_id=approve_step_id,
                employee_allowed=clone_can_action,
                collaborator_id=getattr(clone, "id", None),
            )
            if policy_clone_can_action is False:
                clone_can_action = False

            clone_can_edit_emp = await self._can_update(clone)
            if self.collaborator_policy:
                clone_can_edit_policy = self.collaborator_policy.can_update_draft(
                    clone, expected_editor=self.employee.workflow.editor
                )
                if clone_can_edit_emp and not clone_can_edit_policy:
                    ApiLogger.warning(
                        "CollaboratorPolicy denies clone update while legacy Employee allows",
                        extra={
                            "collaborator_id": getattr(clone, "id", None),
                            "profile_id": getattr(self.employee, "pro_id", None),
                        },
                    )
                item.clone_can_edit = (
                    bool(clone_can_edit_emp) and clone_can_edit_policy
                )
                clone_can_edit = item.clone_can_edit
            else:
                item.clone_can_edit = bool(clone_can_edit_emp)
                clone_can_edit = item.clone_can_edit

            clone_can_delete_emp = await self._can_delete(clone)
            if self.collaborator_policy:
                clone_can_delete_policy = self.collaborator_policy.can_request_delete()
                if clone_can_delete_emp and not clone_can_delete_policy:
                    ApiLogger.warning(
                        "CollaboratorPolicy denies clone delete-request while legacy Employee allows",
                        extra={
                            "collaborator_id": getattr(clone, "id", None),
                            "profile_id": getattr(self.employee, "pro_id", None),
                        },
                    )
                item.clone_can_delete = bool(clone_can_delete_emp) and clone_can_delete_policy
            else:
                item.clone_can_delete = bool(clone_can_delete_emp)

            clone_can_approve_delete_emp = await self._can_approve_delete(clone)
            item.can_approve_delete = bool(clone_can_approve_delete_emp)
            clone_deletion_step = getattr(clone, "deletion_step_id", None) or approve_step_id
            policy_clone_can_approve_delete = self._sync_workflow_policy(
                action="approve_delete",
                step_id=clone_deletion_step,
                employee_allowed=item.can_approve_delete,
                collaborator_id=getattr(clone, "id", None),
            )
            if policy_clone_can_approve_delete is False:
                item.can_approve_delete = False

        if (
            isinstance(self.employee, TrinhThiLe) == True
        ) and item.state == WorkflowEnum.STATE_BBT_APPROVED:
            can_deactive = True

        item.clone_can_action = clone_can_action
        item.clone_can_edit = clone_can_edit
        item.can_reupdate = can_reupdate
        item.can_deactive = can_deactive

        if item.deletion_step_id:
            item.request_type = WorkflowEnum.REQUEST_TYPE_DELETION

        return clone

    def _extract_follower_profile_ids(
        self, collaborator: Collaborator
    ) -> list[int]:
        follower_ids: list[int] = []
        followers = getattr(collaborator, "followers", None)
        if not followers:
            return follower_ids

        for follower in followers:
            profile_id: Optional[int] = getattr(follower, "profile_id", None)
            if profile_id is None:
                profile = getattr(follower, "profile", None)
                if profile is not None:
                    profile_id = getattr(profile, "id", None)
            if profile_id is not None:
                try:
                    follower_ids.append(int(profile_id))
                except (TypeError, ValueError):
                    continue
        return follower_ids

    def _workflow_policy_can(
        self,
        action: str,
        step_id: int | None,
        *,
        use_secret: bool = False,
    ) -> bool | None:
        if not self.workflow_policy or step_id is None:
            return None

        if action == "approve":
            return self.workflow_policy.can_approve(step_id, use_secret=use_secret)
        if action == "reject":
            return self.workflow_policy.can_reject(step_id, use_secret=use_secret)
        if action == "approve_delete":
            return self.workflow_policy.can_approve_delete(
                step_id, use_secret=use_secret
            )
        return None

    def _sync_workflow_policy(
        self,
        *,
        action: str,
        step_id: int | None,
        employee_allowed: bool,
        collaborator_id: int | None = None,
        use_secret: bool = False,
    ) -> bool | None:
        policy_allowed = self._workflow_policy_can(
            action, step_id, use_secret=use_secret
        )

        if employee_allowed and policy_allowed is False:
            ApiLogger.warning(
                "WorkflowPolicy denies action while legacy Employee allows",
                extra={
                    "action": action,
                    "step_id": step_id,
                    "collaborator_id": collaborator_id,
                    "profile_id": getattr(self.employee, "pro_id", None),
                },
            )

        return policy_allowed

    def _ensure_collaborator_policy_permission(
        self,
        *,
        action: str,
        collaborator: Collaborator,
        follower_ids: Optional[list[int]] = None,
    ) -> None:
        if not self.collaborator_policy:
            return

        allowed = True

        if action == "view":
            allowed = self.collaborator_policy.can_view(
                collaborator,
                follower_profile_ids=follower_ids or [],
            )
        elif action == "update":
            allowed = self.collaborator_policy.can_update_draft(
                collaborator, expected_editor=self.employee.workflow.editor
            )
        elif action == "delete_request":
            allowed = self.collaborator_policy.can_request_delete()
        elif action == "delete_execute":
            allowed = self.collaborator_policy.can_execute_delete()
        elif action == "reupdate":
            allowed = self.collaborator_policy.can_request_reupdate()
        elif action == "deactivate":
            allowed = self.collaborator_policy.can_deactivate()
        elif action == "activate":
            allowed = self.collaborator_policy.can_activate()

        if not allowed:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN, detail="Không có quyền thực hiện!"
            )

    # ------------------------------------------------------------------
    # Role scope helpers (dần thay thế Employee filters)
    # ------------------------------------------------------------------

    def _determine_effective_role(self) -> str:
        priority = [
            "SPECIAL",
            "XUAN_TOAN",
            "BBT",
            "TRINH_THI_LE",
            "TRUONG_PHONG",
            "ANYONE",
        ]
        for code in priority:
            if code in self._role_codes:
                return code
        return "ANYONE"

    def _follower_subquery(self):
        if self._profile_id is None:
            return None
        return (
            select(CollaboratorFollower.collaborator_id)
            .where(CollaboratorFollower.profile_id == self._profile_id)
            .scalar_subquery()
        )

    def _pending_transfer_subquery(self):
        return (
            select(Transfer.collaborator_id)
            .where(Transfer.next_step_id.isnot(None))
            .scalar_subquery()
        )

    def _department_scope_ids(self) -> list[int]:
        ids: list[int] = []
        if self._head_department_id is not None:
            ids.append(self._head_department_id)
        for dep_id in self._department_ids:
            if dep_id not in ids:
                ids.append(dep_id)
        return ids

    def _apply_role_scope_filter(self, query, *, has_search: bool):
        role = self._determine_effective_role()
        if role == "SPECIAL":
            return query
        if role in {"TRINH_THI_LE", "BBT", "XUAN_TOAN"}:
            if not has_search:
                return query.where(
                    Collaborator.state == WorkflowEnum.STATE_BBT_APPROVED
                )
            return query
        if role == "TRUONG_PHONG":
            return self._apply_truong_phong_scope(query, has_search=has_search)
        # ANYONE mặc định
        return self._apply_anyone_scope(query, has_search=has_search)

    def _apply_anyone_scope(self, query, *, has_search: bool):
        conditions = []
        if self._profile_id is not None:
            conditions.append(Collaborator.proposer_id == self._profile_id)
        follower_subquery = self._follower_subquery()
        if follower_subquery is not None:
            conditions.append(Collaborator.id.in_(follower_subquery))

        if conditions:
            query = query.where(or_(*conditions))

        if not has_search:
            pending_subquery = self._pending_transfer_subquery()
            query = query.where(Collaborator.id.in_(pending_subquery))
        return query

    def _apply_truong_phong_scope(self, query, *, has_search: bool):
        conditions = []
        dept_ids = self._department_scope_ids()
        if dept_ids:
            conditions.append(Collaborator.department_id.in_(dept_ids))
        if self._profile_id is not None:
            conditions.append(Collaborator.proposer_id == self._profile_id)
        follower_subquery = self._follower_subquery()
        if follower_subquery is not None:
            conditions.append(Collaborator.id.in_(follower_subquery))

        if conditions:
            query = query.where(or_(*conditions))

        if not has_search:
            pending_subquery = self._pending_transfer_subquery()
            query = query.where(Collaborator.id.in_(pending_subquery))
        return query


    async def get_newest_clone(self, item: Collaborator) -> Collaborator | None:
        return await self.uow.session.scalar(
                select(Collaborator)
                .where(Collaborator.parent_id == item.id)
                .where(Collaborator.active)
                .order_by(text("id desc"))
            )

    async def add_fields_to_collaborator(self, collaborator_id: int, data: CollaborativeFieldInsert) -> None:
        collaborator = await self.validator.valid_collaborator_id(collaborator_id)
        can_update_policy = True
        if self.collaborator_policy:
            can_update_policy = self.collaborator_policy.can_update_draft(
                collaborator, expected_editor=self.employee.workflow.editor
            )
        # Legacy allows?
        can_update_emp = await self._can_update(collaborator)
        if can_update_emp and not can_update_policy:
            ApiLogger.warning(
                "CollaboratorPolicy denies field update while legacy allows",
                extra={"collaborator_id": collaborator_id, "profile_id": self.employee.pro_id},
            )
        await self.col_field_service.handle_insert(
            collaborator_id, data.fields, employee=self.employee
        )

    async def remove_fields_from_collaborator(self, collaborator_id: int, data: CollaborativeFieldRemove) -> None:
        collaborator = await self.validator.valid_collaborator_id_with_relationships(collaborator_id)
        can_update_policy = True
        if self.collaborator_policy:
            can_update_policy = self.collaborator_policy.can_update_draft(
                collaborator, expected_editor=self.employee.workflow.editor
            )
        can_update_emp = await self._can_update(collaborator)
        if can_update_emp and not can_update_policy:
            ApiLogger.warning(
                "CollaboratorPolicy denies field remove while legacy allows",
                extra={"collaborator_id": collaborator_id, "profile_id": self.employee.pro_id},
            )
        await self.col_field_service.handle_remove(
            collaborator_id, data, employee=self.employee
        )

    async def add_contents_to_collaborator(self, collaborator_id: int, data: CollaborativeContentInsert) -> None:
        collaborator = await self.validator.valid_collaborator_id(collaborator_id)
        can_update_policy = True
        if self.collaborator_policy:
            can_update_policy = self.collaborator_policy.can_update_draft(
                collaborator, expected_editor=self.employee.workflow.editor
            )
        can_update_emp = await self._can_update(collaborator)
        if can_update_emp and not can_update_policy:
            ApiLogger.warning(
                "CollaboratorPolicy denies content update while legacy allows",
                extra={"collaborator_id": collaborator_id, "profile_id": self.employee.pro_id},
            )
        await self.col_content_service.handle_insert(
            collaborator_id, data.contents, employee=self.employee
        )

    async def remove_contents_from_collaborator(self, collaborator_id: int, data: CollaborativeContentRemove) -> None:
        collaborator = await self.validator.valid_collaborator_id(collaborator_id)
        can_update_policy = True
        if self.collaborator_policy:
            can_update_policy = self.collaborator_policy.can_update_draft(
                collaborator, expected_editor=self.employee.workflow.editor
            )
        can_update_emp = await self._can_update(collaborator)
        if can_update_emp and not can_update_policy:
            ApiLogger.warning(
                "CollaboratorPolicy denies content remove while legacy allows",
                extra={"collaborator_id": collaborator_id, "profile_id": self.employee.pro_id},
            )
        await self.col_content_service.handle_remove(
            collaborator_id, data, employee=self.employee
        )

    async def add_care_modes_to_collaborator(self, collaborator_id: int, data: CareModeInsert) -> None:
        collaborator = await self.validator.valid_collaborator_id(collaborator_id)
        can_update_policy = True
        if self.collaborator_policy:
            can_update_policy = self.collaborator_policy.can_update_draft(
                collaborator, expected_editor=self.employee.workflow.editor
            )
        can_update_emp = await self._can_update(collaborator)
        if can_update_emp and not can_update_policy:
            ApiLogger.warning(
                "CollaboratorPolicy denies care-mode update while legacy allows",
                extra={"collaborator_id": collaborator_id, "profile_id": self.employee.pro_id},
            )
        await self.col_caremode_service.handle_insert(
            collaborator_id, data.care_modes, employee=self.employee, delete_col_care_mode=True
        )

    async def remove_care_modes_from_collaborator(self, collaborator_id: int, data: CareModeRemove) -> None:
        collaborator = await self.validator.valid_collaborator_id_with_relationships(collaborator_id)
        can_update_policy = True
        if self.collaborator_policy:
            can_update_policy = self.collaborator_policy.can_update_draft(
                collaborator, expected_editor=self.employee.workflow.editor
            )
        can_update_emp = await self._can_update(collaborator)
        if can_update_emp and not can_update_policy:
            ApiLogger.warning(
                "CollaboratorPolicy denies care-mode remove while legacy allows",
                extra={"collaborator_id": collaborator_id, "profile_id": self.employee.pro_id},
            )
        await self.col_caremode_service.handle_remove(
            collaborator_id, data, employee=self.employee
        )

    async def send_noti_to_collaborators_close_to_bitrhday(
        self, fureture_days: int | None = None
    ) -> bool:
        future_date = self.get_furture_day(14)
        future_date_2 = self.get_furture_day(2)
        stmt = select(Collaborator.email, Collaborator.full_name).where(
            or_(
                and_(
                    extract("month", Collaborator.birth_day) == future_date.month,
                    extract("day", Collaborator.birth_day) == future_date.day,
                ),
                and_(
                    extract("month", Collaborator.birth_day) == future_date_2.month,
                    extract("day", Collaborator.birth_day) == future_date_2.day,
                ),
            ),
            Collaborator.state == WorkflowEnum.STATE_BBT_APPROVED,
            Collaborator.is_active == True,
        )

        items = (await self.uow.session.execute(stmt)).all()

        formatted_future_date = future_date.strftime("%d-%m-%Y")
        subject = "[Cộng tác viên Chuyên gia]"

        for item in items:
            content = f"Ngày {formatted_future_date} sắp tới là sinh nhật của cộng tác viên {item.full_name}"
            rs = await self.noti_service.send_to_email(
                item.email, subject, content, "html"
            )

        return True

    def get_furture_day(self, fureture_days: int | None = None) -> datetime:
        current_date = datetime.now()
        future_date = current_date + timedelta(days=fureture_days)
        return future_date

    async def handle_fast_process(self, input: FastProcessIn) -> dict[str, Any]:
        # from depends.factory import PeopleFactory
        # self.employee = await PeopleFactory().create_employee(RoleEnum.ROLE_SPECIAL, -1, 'special')
        try:
            pass
        except Exception:
            # Logging should never break the flow
            pass
        match input.action:
            case "approve":
                # Duyệt
                collaborator = await self.approve_and_send_noti(input.collaborator_id)
            case "reject":
                # Từ chối duyệt
                collaborator = await self.reject(input.collaborator_id, "")
            case "approve_delete":
                # Duyệt yêu cầu xóa
                collaborator = await self.approve_delete(input.collaborator_id)
            case _:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Không tìm thấy action",
                )

        return collaborator

    async def assign_follower(self, collaborator_id: int, pro_ids: list[int]) -> bool:
        collaborator: Collaborator = (
            await self.validator.valid_collaborator_id_with_relationships(
                collaborator_id
            )
        )

        # Policy pre-check: should align with update-draft semantics
        policy_allowed = True
        if self.collaborator_policy:
            policy_allowed = self.collaborator_policy.can_update_draft(
                collaborator, expected_editor=self.employee.workflow.editor
            )

        if isinstance(self.employee, TruongPhong | TrinhThiLe):
            if self.collaborator_policy and not policy_allowed:
                ApiLogger.warning(
                    "CollaboratorPolicy denies follower assignment while legacy allows",
                    extra={
                        "collaborator_id": getattr(collaborator, "id", None),
                        "profile_id": self.employee.pro_id,
                        "role": type(self.employee).__name__,
                    },
                )
            # for pro_id in pro_ids:

            # await self.col_repo.update(collaborator.id,
            #                            {
            #                                'proposer_id': pro_id,
            #                                # 'proposer_full_name': WorkflowEnum.STATE_STOPPED,
            #                                # 'proposer_dep_id': [pro_id],
            #                            },
            #                            with_commit=False)
            q_obj = (
                delete(CollaboratorFollower)
                .where(CollaboratorFollower.collaborator_id == collaborator_id)
                .execution_options(synchronize_session="fetch")
            )
            uow = self.uow
            await uow.session.execute(q_obj)
            for pro_id in pro_ids:
                association = CollaboratorFollower(
                    collaborator_id=collaborator_id,
                    profile_id=pro_id,
                )
                uow.session.add(association)
            # profiles = (await uow.session.scalars(select(Profile).where(Profile.id.in_(pro_ids)))).all()
            # collaborator.followers.extend(profiles)
            # collaborator.followers.extend(profiles)
            await uow.commit()
            # Set secret cho employee trước khi gửi notification
            self.employee.secret = get_binascii()
            await self.send_noti(EventEnum.ASSIGN_CARETAKER.value, collaborator)
            return True

        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)

    async def import_collaborators(
        self, start_row: int, end_row: int
    ) -> dict[str, Any]:
        df = pd.read_excel(
            "cmd/collaborator_import.xlsx", skiprows=1, keep_default_na=False
        )
        rows = df.values
        current_row = start_row - 2
        for row in rows:
            if current_row > 3:
                stt = clean_str_to_import(row[1])
                try:
                    int(stt)
                except:
                    linhvuc = stt
                hoten = clean_str_to_import(row[2])
                # debug_logger.debug(linhvuc)
                # if stt is not None and hoten is not None:
                #     linhvuc = None
                #     continue
                phongban = clean_str_to_import(row[3])
                chucdanh = clean_str_to_import(row[4])
                x1 = clean_str_to_import(row[5])
                x2 = clean_str_to_import(row[6])
                x3 = clean_str_to_import(row[7])
                email = clean_str_to_import(row[9])
                diachi = clean_str_to_import(row[10])
                stk = clean_str_to_import(row[11])
                caremode = clean_str_to_import(row[12])
                ngaysinh = clean_str_to_import(row[13])
                sothich = clean_str_to_import(row[14])
                note = clean_str_to_import(row[15])
                dienthoai = clean_str_to_import(row[8])
                # if dienthoai and dienthoai[0] != '0':
                #     dienthoai = '0' + dienthoai
                # else:
                #     dienthoai = None
                if hoten:
                    contents = []
                    if x1 == "x":
                        contents.append(clean_str_to_import(rows[0][5]))
                        contents.append(clean_str_to_import(rows[1][5]))
                    if x2 == "x":
                        contents.append(clean_str_to_import(rows[0][6]))
                        contents.append(clean_str_to_import(rows[1][6]))
                    if x3 == "x":
                        contents.append(clean_str_to_import(rows[0][7]))
                        contents.append(clean_str_to_import(rows[1][7]))
                    caremodes = caremode.split(".") if caremode else []
                    print(
                        f"""Import prossessing with data: {
                            (
                                phongban,
                                hoten,
                                linhvuc,
                                chucdanh,
                                contents,
                                dienthoai,
                                email,
                                diachi,
                                stk,
                                caremodes,
                                ngaysinh,
                                sothich,
                            )
                        }. Row: {current_row}"""
                    )
                    # field_group = await FieldGroupService().create_if_not_exist({'name': 'Khác'}, {'name': 'Khác'})

                    # data_field = CollaborativeFieldIn(field=phongban, field_group_id=field_group.id)
                    # field = await CollaborativeFieldService().create_if_not_exist({'field': phongban}, data_field, True, with_commit=False)
                    # fields = [FieldIn(field_id=field.id)]
                    fields = []
                    if linhvuc:
                        data_field = CollaborativeFieldIn(field=linhvuc)
                        field = await CollaborativeFieldService(
                            self.db
                        ).create_if_not_exist(
                            {"field": linhvuc}, data_field, True, with_commit=False
                        )
                        fields.append(FieldIn(id=field.id))

                    care_modes = []
                    for caremode in caremodes:
                        caremode = caremode.strip()
                        data_care_mode = CareModeIn(mode=caremode)
                        mode = await CareModeService(self.db).create_if_not_exist(
                            {"mode": caremode}, data_care_mode, True, with_commit=False
                        )
                        care_modes.append(CollaboratorCareModeIn(id=mode.id))

                    data_contents = []
                    for content in contents:
                        content = content.strip()
                        data_content = CollaborativeContentIn(content=content)
                        content = await ContentService(
                            self.uow.session
                        ).create_if_not_exist(
                            {"content": content}, data_content, True, with_commit=False
                        )
                        data_contents.append(ContentIn(id=content.id))

                    # data_collaborator_field = CollaborativeFieldInsert()
                    # data_collaborator_content = CollaborativeContentInsert()
                    # data_collaborator_caremode = CareModeInsert()
                    dep = await DepartmentService(self.uow.session).search(
                        {"name": phongban}
                    )
                    data_collaborator = CollaboratorWithRelationshipIn(
                        # proposer_id=le['id'],
                        # proposer_full_name=le['full_name'],
                        full_name=hoten,
                        department_id=dep.id,
                        collaborator_position=chucdanh,
                        phone=dienthoai,
                        email=email,
                        address=diachi,
                        bank_account=stk,
                        # birth_day=format_date(ngaysinh),
                        interest=sothich,
                        note=note,
                        fields=fields,
                        contents=data_contents,
                        care_modes=care_modes,
                    )
                    # data_collaborator = data_collaborator.dict()
                    # data_collaborator.fields = data_field
                    # data_collaborator.care_modes = data_care_modes
                    # data_collaborator.contents = data_contents
                    # db.add(data_collaborator)
                    # print(data_collaborator)
                    # parent = Parent(name="Parent", children=[Child(name="Child")])
                    if ngaysinh and ngaysinh != "NaT":
                        data_collaborator.birth_day = format_date(ngaysinh)
                    workflow = Workflow(
                        step_id=WorkflowEnum.STEP_ID_BBT,
                        next_step_id=None,
                        to_target=WorkflowEnum.TARGET_BTT,
                        after_state=WorkflowEnum.STATE_BBT_APPROVED,
                        editor=WorkflowEnum.BBT_EDITOR,
                    )
                    self.employee.workflow = workflow
                    collaborator = await self.propose(
                        data_collaborator, with_commit=False
                    )

                    # self.employee = BanBienTap(1,5,'test', workflow=workflow,token=None)
                    # selfRoleEnum.ROLE_BBT, 5, 5, 'Lê Thế Chữ', token=None)
                    # await self.approve(collaborator.id, with_commit=False)

            if current_row == end_row:
                break

            current_row += 1

        await self.uow.commit()
        return True

    async def import_collaborators2(
        self, file: Any, start_row: int, end_row: int
    ) -> dict[str, Any]:
        # Validate row range parameters
        if start_row < 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="start_row phải lớn hơn hoặc bằng 1"
            )
        if end_row < 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="end_row phải lớn hơn hoặc bằng 1"
            )
        if start_row > end_row:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="start_row không thể lớn hơn end_row"
            )

        try:
            df = pd.read_excel(file, skiprows=0, keep_default_na=False)
        except ValueError as e:
            if "Excel file format cannot be determined" in str(e):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="File không đúng định dạng Excel. Vui lòng tải lên file .xlsx hoặc .xls"
                )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Lỗi đọc file Excel: {str(e)}"
            )
        rows = df.values
        current_row = start_row - 1
        # hotens = []
        # collaborators = []
        collaborator_ids = []

        for row in rows:
            stt = clean_str_to_import(row[0])
            hoten = clean_str_to_import(row[1])
            # hotens.append(hoten)
            loai = clean_str_to_import(row[2])
            phongban = clean_str_to_import(row[3])
            chucdanh = clean_str_to_import(row[4])
            linhvucs = clean_str_to_import(row[5])
            noidungs = clean_str_to_import(row[6])
            chedos = clean_str_to_import(row[7])
            sdt = clean_str_to_import(row[8])
            email = clean_str_to_import(row[9])
            diachi = clean_str_to_import(row[10])
            tk = clean_str_to_import(row[11])
            nh = clean_str_to_import(row[12])
            ngaysinh = clean_str_to_import(row[13])
            sothich = clean_str_to_import(row[14])
            ghichu = clean_str_to_import(row[15])
            danhxung = clean_str_to_import(row[16])
            cccd = clean_str_to_import(row[17])
            thue = clean_str_to_import(row[18])
            noicongtac = clean_str_to_import(row[19])
            gioitinh = clean_str_to_import(row[20])
            mxhkhac = clean_str_to_import(row[21])

            if sdt and sdt[0] != "0":
                sdt = "0" + sdt
            else:
                sdt = None

            if not loai:
                loai = "Mặc định"  # Giá trị mặc định nếu loai là None hoặc empty

            loaictv = await CollaboratorTypeService(
                self.uow
            ).create_if_not_exist(
                {"type": loai}, {"type": loai}, True, with_commit=False
            )

            print(
                f"""Import prossessing with data: {
                    (
                        phongban,
                        hoten,
                        linhvucs,
                        chucdanh,
                        noidungs,
                        sdt,
                        email,
                        diachi,
                        tk,
                        nh,
                        chedos,
                        type(ngaysinh),
                        sothich,
                    )
                }. Row: {current_row}"""
            )
            # field_group = await FieldGroupService().create_if_not_exist({'name': 'Khác'}, {'name': 'Khác'})

            # data_field = CollaborativeFieldIn(field=phongban, field_group_id=field_group.id)
            # field = await CollaborativeFieldService().create_if_not_exist({'field': phongban}, data_field, True, with_commit=False)
            # fields = [FieldIn(field_id=field.id)]
            fields = []
            if linhvucs:
                linhvucs = linhvucs.split(".")
                for linhvuc in linhvucs:
                    data_field = CollaborativeFieldIn(field=linhvuc)
                    field = await CollaborativeFieldService(
                        self.uow.session
                    ).create_if_not_exist(
                        {"field": linhvuc}, data_field, True, with_commit=False
                    )
                    fields.append(FieldIn(id=field.id))

            care_modes = []
            if chedos:
                chedos = chedos.split(".")
                for caremode in chedos:
                    caremode = caremode.strip()
                    data_care_mode = CareModeIn(mode=caremode)
                    mode = await CareModeService(self.uow.session).create_if_not_exist(
                        {"mode": caremode}, data_care_mode, True, with_commit=False
                    )
                    care_modes.append(CollaboratorCareModeIn(id=mode.id))

            data_contents = []
            if noidungs:
                noidungs = noidungs.split(".")
                for content in noidungs:
                    content = content.strip()
                    data_content = CollaborativeContentIn(content=content)
                    content = await ContentService(
                        self.uow.session
                    ).create_if_not_exist(
                        {"content": content}, data_content, True, with_commit=False
                    )
                    data_contents.append(ContentIn(id=content.id))

            # data_collaborator_field = CollaborativeFieldInsert()
            # data_collaborator_content = CollaborativeContentInsert()
            # data_collaborator_caremode = CareModeInsert()
            dep = await DepartmentService(self.uow, self.employee).search(phongban)
            if not dep:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Không tìm thấy phòng ban đề xuất",
                )
            gender_map = {
                "Nam": 1,
                "Nữ": 2,
            }
            data_collaborator = CollaboratorWithRelationshipIn(
                # proposer_id=le['id'],
                # proposer_full_name=le['full_name'],
                full_name=hoten,
                department_id=dep.id,
                collaborator_position=chucdanh,
                phone=sdt,
                email=email,
                address=diachi,
                type=loaictv.id,
                bank_account=tk,
                bank_branch=nh,
                interest=sothich,
                workplace=noicongtac,
                note=ghichu,
                title=danhxung,
                identification_card=cccd,
                tax=thue,
                other_social=mxhkhac,
                fields=fields,
                contents=data_contents,
                care_modes=care_modes,
                gender=gender_map[gioitinh] if gioitinh in gender_map else 0,
            )
            # debug_logger.debug(type(ngaysinh))
            # debug_logger.debug(ngaysinh)
            if ngaysinh and ngaysinh != "NaT":
                data_collaborator.birth_day = format_date(ngaysinh)
            # data_collaborator = data_collaborator.dict()
            # data_collaborator.fields = data_field
            # data_collaborator.care_modes = data_care_modes
            # data_collaborator.contents = data_contents
            # db.add(data_collaborator)
            # print(data_collaborator)
            # parent = Parent(name="Parent", children=[Child(name="Child")])
            workflow = Workflow(
                step_id=WorkflowEnum.STEP_ID_BBT,
                next_step_id=None,
                to_target=WorkflowEnum.TARGET_BTT,
                after_state=WorkflowEnum.STATE_BBT_APPROVED,
                editor=WorkflowEnum.BBT_EDITOR,
            )
            self.employee.workflow = workflow
            collaborator = await self.propose(data_collaborator, with_commit=False)
            collaborator_ids.append(str(collaborator.id))
        await self.uow.commit()
        return
            # collaborators.append(collaborator)
        # Sử dụng hàm build_department_position_search đã được sửa để tìm trưởng phòng
        search_condition = build_department_position_search(
            self.uow.session,
            dep.id,
            WorkflowEnum.TARGET_TRUONG_PHONG_IDENTIFIER
        )
        # Thực hiện query trực tiếp với raw SQL để tránh lỗi bind parameter
        raw_sql = f"SELECT user_id, full_name, gender FROM profile WHERE {search_condition}"
        results = (
            await self.uow.session.execute(text(raw_sql))
        ).all()
        if not results:
            raise HTTPException(404, detail="Không tìm thấy trưởng phòng của pb này")
        user_ids = []
        receivers = []
        genders = []
        for item in results:
            user_ids.append(item.user_id)
            receivers.append(item.full_name)
            genders.append(item.gender)

        gender_text = get_gender_text_attribute(genders[0])
        subject_tag = "[Cộng tác viên chuyên gia]"
        subject = (
            f"{subject_tag} Danh sách hồ sơ chuyên gia vừa được thêm vào phòng ban."
        )
        content = f"Vừa có danh sách hồ sơ chuyên gia được đề thêm vào phòng ban của {gender_text}. Đề nghị {gender_text} xem xét phân công người phụ trách để chăm sóc chuyên gia."
        receiver_text = f"{gender_text} {receivers[0]}"
        url = (
            config("FE_BASE_URL")
            + "collaborator/collaborative?collaborator_ids="
            + ",".join(collaborator_ids)
        )
        html_content = await get_email_template(
            self.uow.session,
            content,
            collaborator,
            ["list"],
            self.employee.secret,
            custom_url=url,
            receiver_text=receiver_text,
            is_import_excel=True,
        )

        email_data = EmailData(html_content, subject, user_ids)

        # Create NotificationRequest object
        from cores.repository.rpc.noti import NotificationRequest

        notification_request = NotificationRequest(
            service_management_id="collaborator",
            table_management_id="collaborator",
            to_list_user_id=email_data.email_to,
            subject=email_data.subject,
            content=email_data.html_content,
            content_type="html",
        )

        await self.noti_service.push_notify(notification_request)

        # debug_logger.debug(email_data)
        # if current_row == end_row:
        #     break

        # current_row += 1

        await self.uow.commit()
        return user_ids

    # ------------------------------------------------------------------
    # Policy-based permission helpers (thay thế Employee.check_can_*)
    # ------------------------------------------------------------------

    async def _can_view_detail(self, collaborator: Collaborator, follower_ids: list[int] | None = None) -> bool:
        """Kiểm tra quyền xem chi tiết hồ sơ."""
        # Logic view detail rất phức tạp với handle_step_has_come để tạo Transfer và cập nhật editor
        # Tạm thời sử dụng logic legacy cho đến khi implement đầy đủ policy
        try:
            await self.employee.check_can_view_detail(collaborator)
            return True
        except HTTPException:
            return False

    async def _can_update(self, collaborator: Collaborator) -> bool:
        """Kiểm tra quyền cập nhật hồ sơ."""
        # Logic update rất phức tạp với TruongPhong vs TrinhThiLe
        # Tạm thời sử dụng logic legacy cho đến khi implement đầy đủ policy
        try:
            await self.employee.check_can_update(collaborator)
            return True
        except HTTPException:
            return False

    async def _can_approve(self, collaborator: Collaborator, secret: str | None = None) -> bool:
        """Kiểm tra quyền duyệt hồ sơ."""
        if self._workflow_policy:
            step_id = self.employee.workflow.step_id
            return self._workflow_policy_can("approve", step_id, use_secret=bool(secret))
        # Fallback to legacy
        try:
            await self.employee.check_can_approve(collaborator, secret=secret)
            return True
        except HTTPException:
            return False

    async def _can_reject(self, collaborator: Collaborator, newest_transfer: Transfer, 
                         proposer_transfer: Transfer, secret: str | None = None) -> bool:
        """Kiểm tra quyền từ chối hồ sơ."""
        if self._workflow_policy:
            step_id = self.employee.workflow.step_id
            return self._workflow_policy_can("reject", step_id, use_secret=bool(secret))
        # Fallback to legacy
        try:
            await self.employee.check_can_reject(collaborator, newest_transfer, proposer_transfer, secret=secret)
            return True
        except HTTPException:
            return False

    async def _can_delete(self, collaborator: Collaborator) -> bool:
        """Kiểm tra quyền xóa hồ sơ."""
        if self.collaborator_policy:
            # Kiểm tra xem có thể xóa trực tiếp hay cần tạo yêu cầu
            if self.collaborator_policy.can_execute_delete():
                return True
            return self.collaborator_policy.can_request_delete()
        # Fallback to legacy
        try:
            await self.employee.check_can_delete(collaborator)
            return True
        except HTTPException:
            return False

    async def _can_approve_delete(self, collaborator: Collaborator, secret: str | None = None) -> bool:
        """Kiểm tra quyền duyệt yêu cầu xóa."""
        if self._workflow_policy:
            step_id = getattr(self.employee, 'deletion_step_id', None)
            return self._workflow_policy_can("approve_delete", step_id, use_secret=bool(secret))
        # Fallback to legacy
        try:
            await self.employee.check_can_approve_delete(collaborator, secret=secret)
            return True
        except HTTPException:
            return False

    async def _can_reupdate(self, collaborator: Collaborator) -> bool:
        """Kiểm tra quyền yêu cầu cập nhật lại."""
        # Logic reupdate phức tạp, cần kiểm tra trạng thái collaborator
        # Tạm thời sử dụng logic legacy cho đến khi implement đầy đủ policy
        try:
            await self.employee.check_can_reupdate(collaborator)
            return True
        except HTTPException:
            return False

    async def _ensure_can_view_detail(self, collaborator: Collaborator, follower_ids: list[int] | None = None) -> None:
        """Đảm bảo có quyền xem chi tiết, raise HTTPException nếu không."""
        if not await self._can_view_detail(collaborator, follower_ids):
            raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Không có quyền xem chi tiết!")

    async def _ensure_can_update(self, collaborator: Collaborator) -> None:
        """Đảm bảo có quyền cập nhật, raise HTTPException nếu không."""
        if not await self._can_update(collaborator):
            raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Không có quyền cập nhật!")

    async def _ensure_can_approve(self, collaborator: Collaborator, secret: str | None = None) -> None:
        """Đảm bảo có quyền duyệt, raise HTTPException nếu không."""
        if not await self._can_approve(collaborator, secret):
            raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Không có quyền duyệt!")

    async def _ensure_can_reject(self, collaborator: Collaborator, newest_transfer: Transfer, 
                                proposer_transfer: Transfer, secret: str | None = None) -> None:
        """Đảm bảo có quyền từ chối, raise HTTPException nếu không."""
        if not await self._can_reject(collaborator, newest_transfer, proposer_transfer, secret):
            raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Không có quyền từ chối!")

    async def _ensure_can_delete(self, collaborator: Collaborator) -> None:
        """Đảm bảo có quyền xóa, raise HTTPException nếu không."""
        if not await self._can_delete(collaborator):
            raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Không có quyền xóa!")

    async def _ensure_can_approve_delete(self, collaborator: Collaborator, secret: str | None = None) -> None:
        """Đảm bảo có quyền duyệt xóa, raise HTTPException nếu không."""
        if not await self._can_approve_delete(collaborator, secret):
            raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Không có quyền duyệt xóa!")

    async def _ensure_can_reupdate(self, collaborator: Collaborator) -> None:
        """Đảm bảo có quyền yêu cầu cập nhật lại, raise HTTPException nếu không."""
        if not await self._can_reupdate(collaborator):
            raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Không có quyền yêu cầu cập nhật lại!")


class CollaboratorQueryBuilder:
    def __init__(self, db, employee, params: SearchCriteria = None):
        self.db = db
        self.employee = employee
        self.params = params
        self.query = select(Collaborator)

    async def build_query(self):
        self._apply_base_filters()
        self._apply_search_filters()
        self._apply_state_filter()
        return self.query

    def _apply_base_filters(self):
        options = [
            selectinload(Collaborator.type).load_only("type"),
            selectinload(Collaborator.followers).load_only("id", "full_name"),
            selectinload(Collaborator.department).load_only("name"),
            selectinload(Collaborator.fields).load_only("field"),
            selectinload(Collaborator.contents).load_only("content"),
            selectinload(Collaborator.care_modes).load_only("mode"),
        ]

        self.query = self.query.options(*options).where(Collaborator.active)
        #     .where(Collaborator.active)\
        #     .where(Collaborator.parent_id == None)\
        #     .where(Collaborator.state != WorkflowEnum.STATE_STOPPED)

        self.query = self.employee.apply_list_filter(self.query)

    def _apply_search_filters(self):
        if self.params.pen_name:
            self.query = self.query.where(
                or_(
                    cast(Collaborator.pen_name, String).ilike(
                        f"%{self.params.pen_name}%"
                    ),
                    Collaborator.full_name.ilike(f"%{self.params.pen_name}%"),
                )
            )
            # if self.params.field_group_id:
            #     self.query = self.query.join(AssociationField).where(
            #         AssociationField.field_id.in_(
            #             select(CollaborativeField.id)
            #             .where(CollaborativeField.field_group_id == self.params.field_group_id)
            #         )
            #     )
        if self.params.collaborator_ids:
            try:
                collaborator_ids = self.params.collaborator_ids.split(",")
                self.query = self.query.where(Collaborator.id.in_(collaborator_ids))
            except Exception:
                pass

        if self.params.is_propose is not None:
            if self.params.is_propose == True:
                self.query = self.query.where(
                    Collaborator.state != CollaboratorEnum.STATE_NOT_PROPOSED
                )
            else:
                self.query = self.query.where(
                    Collaborator.state == CollaboratorEnum.STATE_NOT_PROPOSED
                )

        if self.params.is_deletion_request and self.params.is_deletion_request == True:
            self.query = self.query.where(
                Collaborator.deletion_step_id == self.employee.workflow.step_id
            )

        if self.params.department_id:
            self.query = self.query.where(
                Collaborator.department_id == self.params.department_id
            )

        if self.params.field_ids:
            try:
                field_ids = self.params.field_ids.split(",")
                self.query = self.query.join(AssociationField).where(
                    AssociationField.field_id.in_(field_ids)
                )
            except Exception:
                pass

        if self.params.content_ids:
            try:
                content_ids = self.params.content_ids.split(",")
                self.query = self.query.join(AssociationContent).where(
                    AssociationContent.content_id.in_(content_ids)
                )
            except Exception:
                pass

        if self.params.care_mode_ids:
            try:
                care_mode_ids = self.params.care_mode_ids.split(",")
                self.query = self.query.join(AssociationCareMode).where(
                    AssociationCareMode.care_mode_id.in_(care_mode_ids)
                )
            except Exception:
                pass

        if self.params.collaborator_department:
            self.query = self.query.where(
                Collaborator.collaborator_department.ilike(
                    f"%{self.params.collaborator_department}%"
                )
            )

        if self.params.collaborator_position:
            self.query = self.query.where(
                Collaborator.collaborator_position.ilike(
                    f"%{self.params.collaborator_position}%"
                )
            )

    def _apply_state_filter(self):
        if any(self.params.dict().values()):
            # Khi tìm kiếm thì mới hiện danh sách đã active
            self.query = self.query.where(
                or_(Collaborator.state == WorkflowEnum.STATE_BBT_APPROVED)
            )
            # .where(
            #     or_(
            #         Collaborator.state == WorkflowEnum.STATE_BBT_APPROVED,
            #         Collaborator.deletion_step_id == None
            #         )
            #     )

        else:
            # Khi không tìm kiếm thì chỉ hiện danh sách cần duyệt gồm ds yêu cầu chỉnh sửa hoặc danh sách yêu cầu xóa

            # clone condition
            sub_q = select(Collaborator.parent_id).where(Collaborator.parent_id != None)

            self.query = self.query.where(
                or_(
                    # yêu cầu duyệt
                    Collaborator.state != WorkflowEnum.STATE_BBT_APPROVED,
                    # yêu cầu xóa
                    Collaborator.deletion_step_id != None,
                    # yêu cầu chỉnh sửa
                    and_(
                        Collaborator.state == WorkflowEnum.STATE_BBT_APPROVED,
                        Collaborator.id.in_(sub_q),
                    ),
                )
            )
            # .where(Collaborator.deletion_step_id != None)

    def collaborator_list_by_role(self, options=None, with_search_criteria=False):
        if not with_search_criteria:
            if not isinstance(self.employee, TruongPhong):
                self.query = self.query.options(*options).where(
                    Collaborator.state != WorkflowEnum.STATE_BBT_APPROVED
                )

            self.query = (
                self.query.options(*options)
                .where(Collaborator.active)
                .where(Collaborator.parent_id == None)
                .where(Collaborator.state != WorkflowEnum.STATE_STOPPED)
            )
            if isinstance(self.employee, AnyOne):
                self.query = self.query.options(*options).where(
                    Collaborator.proposer_id == self.employee.pro_id
                )
            elif isinstance(self.employee, TruongPhong):
                self.query = (
                    self.query.options(*options)
                    .where(Collaborator.department_id == self.employee.head_dep_id)
                    .where(
                        or_(
                            Collaborator.state == WorkflowEnum.STATE_NEW,
                            and_(
                                Collaborator.state == WorkflowEnum.STATE_BBT_APPROVED,
                                Collaborator.id.not_in(
                                    select(CollaboratorFollower.collaborator_id)
                                ),
                            ),
                        )
                    )
                )
            elif isinstance(self.employee, TrinhThiLe):
                self.query = self.query.options(*options).where(
                    Collaborator.state == WorkflowEnum.STATE_TRUONG_PHONG_APPROVED
                )
            elif isinstance(self.employee, BanBienTap):
                self.query = self.query.options(*options).where(
                    Collaborator.state == WorkflowEnum.STATE_LE_APPROVED
                )
        else:
            self.query = (
                self.query.options(*options)
                .where(Collaborator.active)
                .where(Collaborator.parent_id == None)
            )

            if isinstance(self.employee, AnyOne):
                self.query = self.query.options(*options).where(
                    Collaborator.state != WorkflowEnum.STATE_STOPPED
                )
            elif isinstance(self.employee, TruongPhong):
                self.query = self.query.options(*options).where(
                    Collaborator.department_id == self.employee.head_dep_id
                )

