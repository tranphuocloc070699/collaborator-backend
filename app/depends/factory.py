from abc import ABC, abstractmethod
from typing import Any

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer
from sqlalchemy import or_, select, text

from app.infrastructure.unit_of_work import UnitOfWork, get_uow
from app.modules.collaborator.domain.models import Collaborator
from app.modules.department.domain.models import Department
from app.modules.profile.domain.models import CollaboratorFollower, Profile
from app.modules.transfer.domain.models import Transfer
from app.shared.enums.collaborator_enum import (
    DepartmentEnum,
    PositionEnum,
    RoleEnum,
    WorkflowEnum,
)
from cores.component.sqlalchemy import async_session
from cores.depends.authorization import check_access_token
from cores.interface.index import CheckPermissionResult
from cores.logger.logging import ApiLogger


class Workflow:
    def __init__(self, step_id, next_step_id, to_target, after_state, editor) -> None:
        self.step_id = step_id  # bước duyệt hiện tại
        self.next_step_id = next_step_id  # bước duyệt kế tiếp
        self.to_target = to_target  # lưu lại mục tiêu hiện tại
        self.after_state = after_state  # trạng thái sau khi duyệt
        self.editor = editor  # người có thể edit


class Employee(ABC):
    def __init__(
        self,
        current_profile,
        workflow: Workflow,
        uow: UnitOfWork,
        head_dep_id: int = None,
        dep_ids_of_current_user: list[int] = [],
        token: str = None,
    ):
        self.uow = uow
        self.user_id = current_profile.user_id
        self.pro_id = current_profile.id
        self.full_name = current_profile.full_name
        self.token = token  # token để check quyền duyệt trong mail
        self.current_profile = current_profile
        self.workflow = workflow
        self.head_dep_id = head_dep_id  # id phòng ban của trưởng phòng
        # danh sách id phòng ban của ng đề xuất
        self.dep_ids_of_current_user = dep_ids_of_current_user
        self.before_state = None
        self.from_item = None
        # Thêm secret cho việc xử lý nhanh trong mail
        self.secret = None
        # Initialize deletion_step_id to prevent AttributeError
        self.deletion_step_id = None

    @abstractmethod
    async def get_proposed_dep_id(self, proposed_dep_id_input: int):
        """Lấy id phòng ban được đề xuất"""
        return proposed_dep_id_input

    @abstractmethod
    def apply_list_filter(self, query) -> None:
        pass

    @abstractmethod
    def apply_list_filter_with_search(self, query) -> None:
        """Filter khi có search criteria - hiển thị toàn bộ hồ sơ (đã duyệt + chưa duyệt)"""
        pass

    @abstractmethod
    async def check_can_view_detail(self, collaborator) -> bool:
        await self.handle_step_has_come(collaborator)

    async def handle_step_has_come(self, collaborator) -> bool:
        from app.modules.transfer.domain.models import Transfer
        from cores.logger.logging import ApiLogger

        newest_transfer = (
            await self.uow.transfer_repository.get_newest_by_collaborator_id(
                collaborator.id
            )
        )


        # Kiểm tra xem có cần tạo transfer mới không
        # Khi TrinhThiLe (step_id=3) xem collaborator, cần tạo transfer mới nếu newest_transfer.next_step_id=2 (chờ TrinhThiLe xem)
        should_create_transfer = (
            newest_transfer
            and newest_transfer.next_step_id == self.workflow.step_id
        )

        if should_create_transfer:
            # Tạo transfer mới
            data_transfer = {
                "collaborator_id": collaborator.id,
                "type": "collaborator",
                "from_item": None,  # Có thể cần serialize collaborator nếu cần
                "to_item": None,
                "step_id": self.workflow.step_id,
                "next_step_id": self.workflow.next_step_id,
                "from_target_id": self.pro_id,
                "to_target": self.workflow.to_target,
                "before_state": collaborator.state,
                "after_state": self.workflow.after_state,
            }

            transfer_obj = Transfer(**data_transfer)
            await self.uow.transfer_repository.insert(transfer_obj, with_commit=False)

            # Cập nhật editor nếu cần
            if self.workflow.editor != collaborator.editor:
                await self.uow.collaborator_repository.update(
                    collaborator.id, {"editor": self.workflow.editor}
                )
                collaborator.editor = self.workflow.editor

            await self.uow.commit()
            return True
        else:
            pass

        return False

    @abstractmethod
    async def check_can_update(
        self, collaborator: Collaborator, with_raise_error: bool = True
    ) -> bool:
        if isinstance(self, TrinhThiLe) or isinstance(self, BanBienTap):
            return True

        # Check if TrinhThiLe has viewed - if yes, TruongPhong cannot update
        # TrinhThiLe viewing creates a transfer with next_step_id=3 (STEP_ID_TRINH_THI_LE)
        # But reject transfers should not block TruongPhong from updating
        if isinstance(self, TruongPhong):
            # Look for transfer created by TrinhThiLe when viewing (step_id=3, after_state=LE_APPROVED)
            le_transfer = await self.uow.session.scalar(
                select(Transfer)
                .where(Transfer.collaborator_id == collaborator.id)
                .where(Transfer.step_id == WorkflowEnum.STEP_ID_TRINH_THI_LE)
                .where(Transfer.after_state == WorkflowEnum.STATE_LE_APPROVED)  # Transfer created by TrinhThiLe view action
            )
            if le_transfer:
                if with_raise_error == True:
                    self.not_auth_response()
                else:
                    return False

        if (
            self.workflow.editor == collaborator.editor
        ) and collaborator.state != WorkflowEnum.STATE_BBT_APPROVED:
            return True

        if with_raise_error == True:
            self.not_auth_response()
        else:
            return False

    async def check_can_approve(
        self, collaborator, with_raise_error: bool = True, secret=None
    ) -> bool:
        newest_transfer = (
            await self.uow.transfer_repository.get_newest_by_collaborator_id(
                collaborator.id
            )
        )

        # Nếu collaborator bị rejected, cho phép approve lại từ step hiện tại
        if collaborator.state == WorkflowEnum.STATE_REJECTED:
            # Tìm transfer có step_id trùng với workflow step_id của user hiện tại
            from sqlalchemy import select

            from app.modules.transfer.domain.models import Transfer

            stmt = select(Transfer).where(Transfer.collaborator_id == collaborator.id)
            result = await self.uow.session.execute(stmt)
            transfers = result.scalars().all()

            for transfer in transfers:
                if transfer.step_id == self.workflow.step_id:
                    self.before_state = transfer.after_state
                    self.from_item = transfer.to_item
                    return True

        if newest_transfer and newest_transfer.next_step_id == self.workflow.step_id:
            self.before_state = newest_transfer.after_state
            self.from_item = newest_transfer.to_item
            return True

        # Trường hợp đặc biệt: BBT approve từ LE_APPROVED sang BBT_APPROVED
        if (collaborator.state == WorkflowEnum.STATE_LE_APPROVED and
            self.workflow.step_id == WorkflowEnum.STEP_ID_BBT and
            newest_transfer and newest_transfer.next_step_id is None):
            self.before_state = newest_transfer.after_state
            self.from_item = newest_transfer.to_item
            return True

        if with_raise_error == True:
            self.not_auth_response()
        else:
            return False

    async def check_can_delete(
        self, collaborator: Collaborator, with_raise_error: bool = True
    ) -> bool:
        if isinstance(self, TrinhThiLe) or isinstance(self, BanBienTap):
            return True

        transfer = await self.uow.session.scalar(
            select(Transfer)
            .where(Transfer.collaborator_id == collaborator.id)
            .where(Transfer.after_state != WorkflowEnum.STATE_REJECTED)
            .where(Transfer.step_id == self.workflow.step_id)
        )

        if transfer:
            if (
                collaborator.deletion_step_id is None
                and collaborator.state == WorkflowEnum.STATE_BBT_APPROVED
            ):
                self.deletion_step_id = transfer.next_step_id

                return True

        if with_raise_error == True:
            self.not_auth_response()
        else:
            return False

    async def check_can_approve_delete(
        self, collaborator: Collaborator, with_raise_error: bool = True, secret=None
    ) -> bool:
        if self.workflow.step_id == collaborator.deletion_step_id:
            self.deletion_step_id = (
                collaborator.deletion_step_id + 1
                if collaborator.deletion_step_id < 4
                else None
            )
            # transfer = await self.db.scalar(
            #     select(Transfer)
            #     .where(Transfer.collaborator_id == collaborator.id)
            #     .where(Transfer.after_state != WorkflowEnum.STATE_REJECTED)
            #     .where(Transfer.step_id == collaborator.deletion_step_id))
            # if transfer:
            #     self.deletion_step_id = transfer.next_step_id
            #     return True

        if with_raise_error == True:
            self.not_auth_response()
        else:
            return False

    # @abstractmethod
    async def check_can_reject(
        self,
        collaborator,
        newest_transfer,
        proposer_transfer,
        with_raise_error: bool = True,
        secret=None,
    ) -> bool:
        newest_transfer = (
            await self.uow.transfer_repository.get_newest_by_collaborator_id(
                collaborator.id
            )
        )


        if newest_transfer and newest_transfer.next_step_id == self.workflow.step_id:
            self.workflow.step_id = newest_transfer.next_step_id
            self.workflow.next_step_id = proposer_transfer.step_id
            self.before_state = newest_transfer.after_state
            self.workflow.after_state = WorkflowEnum.STATE_REJECTED
            self.from_item = newest_transfer.to_item
            self.workflow.to_target = proposer_transfer.from_target_id
            return True

        if with_raise_error == True:
            self.not_auth_response()
        else:
            return False

    async def check_can_reupdate(
        self, collaborator: Collaborator, with_raise_error: bool = True
    ) -> bool:
        # Kiểm tra collaborator có tồn tại không
        if collaborator is None:
            if with_raise_error:
                raise HTTPException(
                    status.HTTP_404_NOT_FOUND,
                    detail="Không tìm thấy CTV"
                )
            return False

        # raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail='Hồ sơ CTV này đã có bản yêu cầu duyệt lại')
        newest_transfer = (
            await self.uow.transfer_repository.get_newest_by_collaborator_id(
                collaborator.id
            )
        )
        # tìm xem đã có yêu cầu csửa chưa
        is_exist = await self.uow.session.scalar(
            select(Collaborator)
            .where(Collaborator.active)
            .where(Collaborator.parent_id == collaborator.id)
        )
        # check xem có phải là ng theo dõi chăm sóc k
        follower = await self.uow.session.scalar(
            select(CollaboratorFollower.collaborator_id)
            .where(CollaboratorFollower.profile_id == self.current_profile.id)
            .where(CollaboratorFollower.collaborator_id == collaborator.id)
        )
        if (
            not is_exist
            and newest_transfer
            and newest_transfer.next_step_id is None
            and collaborator.state == WorkflowEnum.STATE_BBT_APPROVED
            and (follower or collaborator.proposer_id == self.pro_id)
        ):
            self.before_state = newest_transfer.after_state
            self.from_item = newest_transfer.to_item
            self.workflow.after_state = WorkflowEnum.STATE_NEW
            return True

        if with_raise_error == True:
            self.not_auth_response()
        else:
            return False

    def not_auth_response(self):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, detail="Không có quyền thực hiện!"
        )


class AnyOne(Employee):
    async def get_proposed_dep_id(self, proposed_dep_id_input: int):
        # Kiểm tra xem bind có url attribute không (AsyncEngine có, AsyncConnection không)
        dep_id = await self.uow.session.scalar(
            select(Department.id)
            .where(Department.id.in_(self.dep_ids_of_current_user))
            .where(Department.pro_id != None)
        )

        if dep_id is None:
            raise HTTPException(
                status_code=404, detail="Không tìm thấy phòng ban đề xuất"
            )
        return dep_id

    async def check_can_view_detail(self, collaborator: Collaborator) -> bool:
        follower = await self.uow.session.scalar(
            select(CollaboratorFollower.collaborator_id)
            .where(CollaboratorFollower.profile_id == self.current_profile.id)
            .where(CollaboratorFollower.collaborator_id == collaborator.id)
        )

        if collaborator.proposer_id == self.pro_id or follower:
            await self.handle_step_has_come(collaborator)
        else:
            self.not_auth_response()

    async def check_can_update(self, collaborator_id, with_raise_error=True):
        return await super().check_can_update(collaborator_id, with_raise_error)

    def apply_list_filter(self, query) -> None:
        """Mặc định (chưa filter): hiển thị các hồ sơ CTV cần duyệt"""
        # Subquery cho các hồ sơ cần duyệt (có transfer với next_step_id không null)
        sub_q = select(Transfer.collaborator_id).where(
            Transfer.next_step_id.isnot(None)
        )

        # Subquery cho các hồ sơ được theo dõi
        sub_q_follower = select(CollaboratorFollower.collaborator_id).where(
            CollaboratorFollower.profile_id == self.current_profile.id
        )

        # Chỉ hiển thị hồ sơ do chính họ đề xuất hoặc được phân công theo dõi
        # Và chỉ hiển thị hồ sơ cần duyệt (chưa hoàn tất)
        query = query.where(
            or_(
                Collaborator.proposer_id == self.pro_id,
                Collaborator.id.in_(sub_q_follower),
            )
        ).where(
            Collaborator.id.in_(sub_q)  # Chỉ hiển thị hồ sơ cần duyệt
        )

        return query

    def apply_list_filter_with_search(self, query) -> None:
        """Khi có filter: hiển thị toàn bộ hồ sơ CTV (đã duyệt + chưa duyệt)"""
        # Subquery cho các hồ sơ được theo dõi
        sub_q_follower = select(CollaboratorFollower.collaborator_id).where(
            CollaboratorFollower.profile_id == self.current_profile.id
        )

        # Hiển thị toàn bộ hồ sơ (đã duyệt + chưa duyệt) do chính họ đề xuất hoặc được phân công theo dõi
        query = query.where(
            or_(
                Collaborator.proposer_id == self.pro_id,
                Collaborator.id.in_(sub_q_follower),
            )
        )

        return query

    async def check_can_delete(
        self, collaborator: Collaborator, with_raise_error: bool = True
    ) -> bool:
        existing_follower = await self.uow.session.scalar(
            select(CollaboratorFollower.profile_id)
            .where(CollaboratorFollower.profile_id == self.pro_id)
            .where(CollaboratorFollower.collaborator_id == collaborator.id)
        )
        if existing_follower and collaborator.state == WorkflowEnum.STATE_BBT_APPROVED:
            self.deletion_step_id = WorkflowEnum.STEP_ID_TRUONG_PHONG
            return True

        if with_raise_error == True:
            self.not_auth_response()
        else:
            return False


class TruongPhong(Employee):
    async def get_proposed_dep_id(self, proposed_dep_id_input: int):
        # debug_logger.debug(self.dep_ids_of_current_user)
        dep_id = await self.uow.session.scalar(
            select(Department.id)
            .where(Department.id.in_(self.dep_ids_of_current_user))
            .where(Department.pro_id != None)
        )
        if not dep_id:
            raise HTTPException(
                status_code=404, detail="Không tìm thấy phòng ban đề xuất"
            )
        return dep_id

    async def check_can_view_detail(self, collaborator: Collaborator) -> bool:
        if (
            collaborator.proposer_id == self.pro_id
            or self.head_dep_id == collaborator.department_id
        ):
            pass
        else:
            self.not_auth_response()

        await self.handle_step_has_come(collaborator)

    async def check_can_update(self, collaborator_id, with_raise_error=True):
        return await super().check_can_update(collaborator_id, with_raise_error)

    def apply_list_filter(self, query) -> None:
        """Mặc định (chưa filter): hiển thị các hồ sơ CTV cần duyệt"""
        # Subquery cho các hồ sơ cần duyệt (có transfer với next_step_id không null)
        sub_q = select(Transfer.collaborator_id).where(
            Transfer.next_step_id.isnot(None)
        )

        # Subquery cho các hồ sơ được theo dõi
        sub_q_follower = select(CollaboratorFollower.collaborator_id).where(
            CollaboratorFollower.profile_id == self.current_profile.id
        )

        # Hiển thị hồ sơ thuộc phòng ban quản lý hoặc do chính họ đề xuất hoặc được phân công theo dõi
        # Chỉ hiển thị hồ sơ cần duyệt
        query = query.where(
            or_(
                Collaborator.department_id == self.head_dep_id,
                Collaborator.proposer_id == self.pro_id,
                Collaborator.id.in_(sub_q_follower),
            )
        ).where(
            Collaborator.id.in_(sub_q)  # Chỉ hiển thị hồ sơ cần duyệt
        )
        return query

    def apply_list_filter_with_search(self, query) -> None:
        """Khi có filter: hiển thị toàn bộ hồ sơ CTV (đã duyệt + chưa duyệt)"""
        # Subquery cho các hồ sơ được theo dõi
        sub_q_follower = select(CollaboratorFollower.collaborator_id).where(
            CollaboratorFollower.profile_id == self.current_profile.id
        )

        # Hiển thị toàn bộ hồ sơ (đã duyệt + chưa duyệt) thuộc phòng ban quản lý hoặc do chính họ đề xuất hoặc được phân công theo dõi
        query = query.where(
            or_(
                Collaborator.department_id == self.head_dep_id,
                Collaborator.proposer_id == self.pro_id,
                Collaborator.id.in_(sub_q_follower),
            )
        )
        return query

    async def check_can_approve(
        self, collaborator: Collaborator, with_raise_error: bool = True, secret=None
    ) -> bool:
        newest_transfer = (
            await self.uow.transfer_repository.get_newest_by_collaborator_id(
                collaborator.id
            )
        )

        if (
            newest_transfer
            and newest_transfer.next_step_id == self.workflow.step_id
            and self.head_dep_id == collaborator.department_id
        ):
            self.before_state = newest_transfer.after_state
            self.from_item = newest_transfer.to_item
            return True

        if with_raise_error == True:
            self.not_auth_response()
        else:
            return False


class TrinhThiLe(Employee):
    async def get_proposed_dep_id(self, proposed_dep_id_input: int):
        return await super().get_proposed_dep_id(proposed_dep_id_input)

    async def check_can_view_detail(self, collaborator) -> bool:
        return await super().check_can_view_detail(collaborator)

    async def check_can_update(self, collaborator_id, with_raise_error=True):
        return await super().check_can_update(collaborator_id, with_raise_error)

    def apply_list_filter(self, query) -> None:
        """Mặc định (chưa filter): hiển thị tất cả hồ sơ CTV đã được duyệt"""
        # Chỉ hiển thị hồ sơ đã được duyệt (BBT_APPROVED)
        return query.where(
            Collaborator.state == WorkflowEnum.STATE_BBT_APPROVED
        )

    def apply_list_filter_with_search(self, query) -> None:
        """Khi có filter: hiển thị toàn bộ hồ sơ CTV (đã duyệt + chưa duyệt)"""
        # Hiển thị toàn bộ hồ sơ (không filter gì)
        return query


class XuanToan(Employee):
    async def get_proposed_dep_id(self, proposed_dep_id_input: int):
        return await super().get_proposed_dep_id(proposed_dep_id_input)

    async def check_can_view_detail(self, collaborator) -> bool:
        return await super().check_can_view_detail(collaborator)

    async def check_can_update(self, collaborator_id, with_raise_error=True):
        return await super().check_can_update(collaborator_id, with_raise_error)

    async def check_can_delete(
        self, collaborator: Collaborator, with_raise_error: bool = True
    ) -> bool:
        # XUAN_TOAN members can delete any collaborator
        return True

    def apply_list_filter(self, query) -> None:
        """Mặc định (chưa filter): hiển thị tất cả hồ sơ CTV đã được duyệt"""
        # Chỉ hiển thị hồ sơ đã được duyệt (BBT_APPROVED)
        return query.where(
            Collaborator.state == WorkflowEnum.STATE_BBT_APPROVED
        )

    def apply_list_filter_with_search(self, query) -> None:
        """Khi có filter: hiển thị toàn bộ hồ sơ CTV (đã duyệt + chưa duyệt)"""
        # Hiển thị toàn bộ hồ sơ (không filter gì)
        return query

    async def check_can_approve(
        self, collaborator: Collaborator, with_raise_error: bool = True, secret=None
    ) -> bool:
        return False

    async def check_can_reject(
        self,
        collaborator: Collaborator,
        newest_transfer,
        proposer_transfer,
        with_raise_error: bool = True,
        secret=None,
    ) -> bool:
        return False

    async def check_can_approve_delete(
        self, collaborator: Collaborator, with_raise_error: bool = True, secret=None
    ) -> bool:
        return False


class BanBienTap(Employee):
    async def get_proposed_dep_id(self, proposed_dep_id_input: int):
        return await super().get_proposed_dep_id(proposed_dep_id_input)

    async def check_can_view_detail(self, collaborator) -> bool:
        return await super().check_can_view_detail(collaborator)

    async def check_can_update(self, collaborator_id, with_raise_error=True):
        return await super().check_can_update(collaborator_id, with_raise_error)

    async def check_can_delete(
        self, collaborator: Collaborator, with_raise_error: bool = True
    ) -> bool:
        # BBT members can delete any collaborator
        return True

    def apply_list_filter(self, query) -> None:
        """Mặc định (chưa filter): hiển thị tất cả hồ sơ CTV đã được duyệt"""
        # Chỉ hiển thị hồ sơ đã được duyệt (BBT_APPROVED)
        return query.where(
            Collaborator.state == WorkflowEnum.STATE_BBT_APPROVED
        )

    def apply_list_filter_with_search(self, query) -> None:
        """Khi có filter: hiển thị toàn bộ hồ sơ CTV (đã duyệt + chưa duyệt)"""
        # Hiển thị toàn bộ hồ sơ (không filter gì)
        return query


class Special(Employee):
    async def check_can_approve(
        self, collaborator: Collaborator, with_raise_error: bool = True, secret=None
    ) -> bool:
        if collaborator.secret and check_access_token(
            self.current_profile.token, collaborator.secret
        ):
            newest_transfer = (
                await self.uow.transfer_repository.get_newest_by_collaborator_id(
                    collaborator.id
                )
            )

            match newest_transfer.next_step_id:
                case WorkflowEnum.STEP_ID_TRUONG_PHONG:
                    self.full_name == ""
                    self.workflow.step_id = WorkflowEnum.STEP_ID_TRUONG_PHONG
                    self.workflow.next_step_id = WorkflowEnum.STEP_ID_TRINH_THI_LE
                    self.workflow.to_target = WorkflowEnum.TARGET_TRINH_THI_LE
                    self.workflow.after_state = WorkflowEnum.STATE_TRUONG_PHONG_APPROVED
                    self.workflow.editor = WorkflowEnum.TRUONG_PHONG_EDITOR
                    pass
                case WorkflowEnum.STEP_ID_TRINH_THI_LE:
                    self.workflow.step_id = WorkflowEnum.STEP_ID_TRINH_THI_LE
                    self.workflow.next_step_id = WorkflowEnum.STEP_ID_BBT
                    self.workflow.to_target = WorkflowEnum.TARGET_BTT
                    self.workflow.after_state = WorkflowEnum.STATE_LE_APPROVED
                    self.workflow.editor = WorkflowEnum.LE_EDITOR
                case WorkflowEnum.STEP_ID_BBT:
                    self.workflow.step_id = WorkflowEnum.STEP_ID_BBT
                    self.workflow.next_step_id = None
                    self.workflow.to_target = None
                    self.workflow.after_state = WorkflowEnum.STATE_BBT_APPROVED
                    self.workflow.editor = WorkflowEnum.BBT_EDITOR
                    # Xóa secret sau khi hs đã active
                    self.secret = None
                case _:
                    self.workflow.step_id = WorkflowEnum.STEP_ID_ANY_ONE
                    self.workflow.next_step_id = WorkflowEnum.STEP_ID_TRUONG_PHONG
                    self.workflow.to_target = WorkflowEnum.TARGET_TRUONG_PHONG
                    self.workflow.after_state = WorkflowEnum.STATE_NEW
                    self.workflow.editor = WorkflowEnum.OTHER_EDITOR

            self.before_state = newest_transfer.after_state
            self.from_item = newest_transfer.to_item
            return True
        self.not_auth_response()

    async def check_can_reject(
        self,
        collaborator: Collaborator,
        newest_transfer,
        proposer_transfer,
        with_raise_error: bool = True,
        secret=None,
    ) -> bool:
        if collaborator.secret and check_access_token(
            self.current_profile.token, collaborator.secret
        ):
            newest_transfer = (
                await self.uow.transfer_repository.get_newest_by_collaborator_id(
                    collaborator.id
                )
            )
            self.workflow.step_id = newest_transfer.next_step_id
            self.workflow.next_step_id = proposer_transfer.step_id
            self.before_state = newest_transfer.after_state
            self.workflow.after_state = WorkflowEnum.STATE_REJECTED
            self.from_item = newest_transfer.to_item
            self.workflow.to_target = proposer_transfer.from_target_id
            return True
        self.not_auth_response()

    async def check_can_approve_delete(
        self, collaborator: Collaborator, with_raise_error: bool = True, secret=None
    ) -> bool:
        if collaborator.secret and check_access_token(
            self.current_profile.token, collaborator.secret
        ):
            transfer = await self.uow.session.scalar(
                select(Transfer)
                .where(Transfer.collaborator_id == collaborator.id)
                .where(Transfer.after_state != WorkflowEnum.STATE_REJECTED)
                .where(Transfer.step_id == collaborator.deletion_step_id)
            )
            if transfer:
                self.workflow.next_step_id = transfer.next_step_id
                self.deletion_step_id = transfer.next_step_id
                return True

        self.not_auth_response()

    async def get_proposed_dep_id(self, proposed_dep_id_input: int):
        pass

    def apply_list_filter(self, query) -> None:
        # Special role không có filter mặc định
        return query

    def apply_list_filter_with_search(self, query) -> None:
        # Special role hiển thị tất cả khi có search
        return query

    async def check_can_view_detail(self, collaborator) -> bool:
        pass

    async def check_can_update(
        self, collaborator: Collaborator, with_raise_error: bool = True
    ) -> bool:
        pass





# # Abstract Factory
class Role(ABC):
    @abstractmethod
    async def create_employee(
        self,
        role: str,
        user_id,
        full_name,
        head_dep_id=None,
        dep_ids_of_current_user=None,
        position_identifiers=None,
        dep_names=None,
    ):
        pass


class PeopleFactory:
    async def create_employee(
        self,
        uow: UnitOfWork,
        role: str,
        current_profile,
        head_dep_id=None,
        dep_ids_of_current_user=[],
        token: str = None,
    ) -> Employee:
        match role:
            case RoleEnum.ROLE_ANYONE:
                workflow = Workflow(
                    step_id=WorkflowEnum.STEP_ID_ANY_ONE,
                    next_step_id=WorkflowEnum.STEP_ID_TRUONG_PHONG,
                    to_target=WorkflowEnum.TARGET_ANY_ONE,
                    after_state=WorkflowEnum.STATE_NEW,
                    editor=WorkflowEnum.OTHER_EDITOR,
                )
                return AnyOne(
                    current_profile,
                    workflow,
                    uow,
                    head_dep_id,
                    dep_ids_of_current_user,
                    token,
                )
            case RoleEnum.ROLE_TRUONG_PHONG:
                workflow = Workflow(
                    step_id=WorkflowEnum.STEP_ID_TRUONG_PHONG,
                    next_step_id=WorkflowEnum.STEP_ID_TRINH_THI_LE,
                    to_target=WorkflowEnum.TARGET_TRUONG_PHONG,
                    after_state=WorkflowEnum.STATE_TRUONG_PHONG_APPROVED,
                    editor=WorkflowEnum.TRUONG_PHONG_EDITOR,
                )
                return TruongPhong(
                    current_profile,
                    workflow,
                    uow,
                    head_dep_id,
                    dep_ids_of_current_user,
                    token,
                )
            case RoleEnum.ROLE_TRINH_THI_LE:
                workflow = Workflow(
                    step_id=WorkflowEnum.STEP_ID_TRINH_THI_LE,
                    next_step_id=WorkflowEnum.STEP_ID_BBT,
                    to_target=WorkflowEnum.TARGET_TRINH_THI_LE,
                    after_state=WorkflowEnum.STATE_LE_APPROVED,
                    editor=WorkflowEnum.LE_EDITOR,
                )
                return TrinhThiLe(
                    current_profile,
                    workflow,
                    uow,
                    head_dep_id,
                    dep_ids_of_current_user,
                    token,
                )
            case RoleEnum.ROLE_BBT:
                workflow = Workflow(
                    step_id=WorkflowEnum.STEP_ID_BBT,
                    next_step_id=None,
                    to_target=WorkflowEnum.TARGET_BTT,
                    after_state=WorkflowEnum.STATE_BBT_APPROVED,
                    editor=WorkflowEnum.BBT_EDITOR,
                )
                return BanBienTap(current_profile, workflow, uow, token=token)
            case RoleEnum.ROLE_SPECIAL:
                workflow = Workflow(
                    step_id=None,
                    next_step_id=None,
                    to_target=None,
                    after_state=None,
                    editor=None,
                )
                return Special(current_profile, workflow, uow, head_dep_id, token=token)
            case RoleEnum.ROLE_XUAN_TOAN:
                workflow = Workflow(
                    step_id=None,
                    next_step_id=None,
                    to_target=None,
                    after_state=None,
                    editor=None,
                )
                return XuanToan(
                    current_profile, workflow, uow, head_dep_id, token=token
                )


reusable_oauth2 = HTTPBearer(scheme_name="Authorization")


async def get_current_user_profile(
    req: Request,
    uow: UnitOfWork = Depends(get_uow),
) -> Profile:
    """Fetch user information from the provided token."""
    requester: CheckPermissionResult = req.state.requester

    profile = await uow.profile_repository.find_one_by(user_id=requester.user_id)

    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User profile not found"
        )

    return profile


def get_session_factory() -> Any:
    return async_session


async def _get_user_role_from_database(uow: UnitOfWork, profile_id: int) -> RoleEnum | None:
    """
    Lấy role của user từ database thay vì hard-code full_name.
    Trả về role có level cao nhất nếu user có nhiều role.
    """
    try:
        # Query để lấy role có level cao nhất của user
        result = await uow.session.execute(
            text("""
                SELECT r.code, r.level
                FROM auth_profile_roles pr
                JOIN auth_roles r ON pr.role_id = r.id  
                WHERE pr.profile_id = :profile_id
                ORDER BY r.level DESC
                LIMIT 1
            """),
            {"profile_id": profile_id}
        )
        
        row = result.fetchone()
        if row:
            role_code = row[0]
            # Map role code từ database sang RoleEnum
            role_mapping = {
                "ANYONE": RoleEnum.ROLE_ANYONE,
                "TRUONG_PHONG": RoleEnum.ROLE_TRUONG_PHONG, 
                "TRINH_THI_LE": RoleEnum.ROLE_TRINH_THI_LE,
                "BBT": RoleEnum.ROLE_BBT,
                "XUAN_TOAN": RoleEnum.ROLE_XUAN_TOAN,
                "SPECIAL": RoleEnum.ROLE_SPECIAL,
            }
            return role_mapping.get(role_code)
    except Exception as e:
        # Log lỗi nhưng không crash, fallback về logic cũ
        ApiLogger.warning(f"Error getting user role from database: {e}")
    
    return None


async def create_employee(
    req: Request,
    current_user_profile: Profile = Depends(get_current_user_profile),
    uow: UnitOfWork = Depends(get_uow),
) -> Employee:
    people_factory: PeopleFactory = PeopleFactory()
    head_dep_id = -1
    role = RoleEnum.ROLE_ANYONE

    dep_ids_of_current_user = []
    dep_names = []

    if current_user_profile is None:
        # Handle case where profile is not found
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User profile not found"
        )

    if current_user_profile.user_id == -1:
        role = RoleEnum.ROLE_SPECIAL
        profile = Profile(
            id=-1,
            user_id=-1,
            full_name="Special",
            gender=None,
            pro_dep_pos=[],
            department=[],
        )

    else:
        profile = current_user_profile
        # Logic xác định role mới tương tự hàm get_role
        dep_ids_of_current_user, dep_names = [], []
        manager_dep_id = -1
        role = RoleEnum.ROLE_ANYONE

        # Check if current_user_profile is None or missing required fields
        if (
            not current_user_profile
            or not hasattr(current_user_profile, "pro_dep_pos")
            or not current_user_profile.pro_dep_pos
        ):
            pass  # Giữ role mặc định là ROLE_ANYONE
        else:
            for pro_dep_pos in current_user_profile.pro_dep_pos:
                department = pro_dep_pos.get("department") or {}
                position = pro_dep_pos.get("position") or {}
                expertise = pro_dep_pos.get("expertise") or None

                department_name = department.get("name", "")
                position_name = position.get("name", "")
                expertise_name = (
                    expertise.get("name", "") if isinstance(expertise, dict) else ""
                )

                dep_id_val = pro_dep_pos.get("dep_id") or pro_dep_pos.get(
                    "department_id"
                )
                if dep_id_val is not None:
                    dep_ids_of_current_user.append(dep_id_val)
                dep_names.append(department_name)

                parent = (
                    department.get("parent") if isinstance(department, dict) else None
                )
                if parent:
                    parent_id = department.get("parent_id")
                    if parent_id is not None:
                        dep_ids_of_current_user.append(parent_id)
                    dep_names.append(parent.get("name", ""))
                    parent_2 = (
                        parent.get("parent") if isinstance(parent, dict) else None
                    )
                    if parent_2:
                        parent_2_id = parent.get("parent_id")
                        if parent_2_id is not None:
                            dep_ids_of_current_user.append(parent_2_id)
                        dep_names.append(parent_2.get("name", ""))

        # Xác định role dựa trên pro_dep_pos
        for pro_dep_pos in current_user_profile.pro_dep_pos:
            if not pro_dep_pos or "position" not in pro_dep_pos:
                continue

            position = pro_dep_pos["position"]
            department_name = pro_dep_pos.get("department", {}).get("name")
            department_id = pro_dep_pos.get("department", {}).get("id")
            position_identifier = position.get("identifier") if position else None
            position_name = position.get("name", "")

            if department_id:
                dep_ids_of_current_user.append(department_id)
                dep_names.append(department_name or "")

            # Thêm parent departments
            parent = pro_dep_pos.get("department", {}).get("parent")
            if parent:
                parent_id = parent.get("id")
                if parent_id is not None:
                    dep_ids_of_current_user.append(parent_id)
                dep_names.append(parent.get("name", ""))

                # Thêm parent level 2
                parent_2 = parent.get("parent") if isinstance(parent, dict) else None
                if parent_2:
                    parent_2_id = parent.get("parent_id")
                    if parent_2_id is not None:
                        dep_ids_of_current_user.append(parent_2_id)
                    dep_names.append(parent_2.get("name", ""))

            # Chuẩn hóa tên phòng ban để so sánh không phân biệt hoa/thường và chấp nhận alias
            dep_lower = (department_name or "").strip().lower()
            phong_hanh_chinh_aliases = {
                DepartmentEnum.PHONGHANHCHINH.value.strip().lower(),  # 'ban tổ chức hành chính'
                "phòng hành chính",
                "ban hành chính",
                "ban tổ chức hành chính",
            }
            phong_cntt_aliases = {
                DepartmentEnum.PHONGCNTT.value.strip().lower(),  # 'phòng công nghệ thông tin'
                "ban công nghệ thông tin",
                "phòng công nghệ thông tin",
            }

            # Kiểm tra role từ database trước, fallback về hard-code full_name
            user_role = await _get_user_role_from_database(uow, current_user_profile.id)
            if user_role:
                role = user_role
                if role == RoleEnum.ROLE_TRUONG_PHONG:
                    manager_dep_id = department_id if department_id is not None else -1
                break
            
            # Fallback: Ưu tiên mapping user cụ thể trước khi xét department (legacy)
            elif current_user_profile.full_name == "NGUYỄN VĂN LỢI":
                role = RoleEnum.ROLE_ANYONE
                break
            elif current_user_profile.full_name == "TRỊNH THỊ LỆ":
                role = RoleEnum.ROLE_TRINH_THI_LE
                break
            elif current_user_profile.full_name == "PHAN NGHỆ ĐÔ":
                role = RoleEnum.ROLE_TRUONG_PHONG
                manager_dep_id = department_id if department_id is not None else -1
                break
            elif current_user_profile.full_name == "ĐINH MINH TRUNG":
                role = RoleEnum.ROLE_BBT
                break
            elif current_user_profile.full_name == "TRẦN XUÂN TOÀN" or current_user_profile.full_name == "PHẠM ANH PHI" or current_user_profile.full_name == "NGUYỄN HOÀI NAM":
                role = RoleEnum.ROLE_XUAN_TOAN
                break
            elif (
                (
                    current_user_profile.full_name == "TRẦN XUÂN TOÀN"
                    and dep_lower == DepartmentEnum.BANBIENTAP.value.strip().lower()
                )
                or current_user_profile.full_name == "PHẠM ANH PHI"
                or current_user_profile.full_name == "NGUYỄN THANH NHÃ"
                or current_user_profile.full_name == "Nguyễn Thị Thanh Kiều"
                or (
                    current_user_profile.full_name == "NGUYỄN HOÀI NAM"
                    and dep_lower == "tổ frontend"
                )
            ):
                role = RoleEnum.ROLE_XUAN_TOAN
                break
            # Ưu tiên xác định vai Trưởng phòng theo chức danh trước khi gán theo phòng ban
            elif position_name in [
                PositionEnum.TRUONGBAN.value,
                PositionEnum.TRUONGPHONG.value,
            ]:
                role = RoleEnum.ROLE_TRUONG_PHONG
                manager_dep_id = dep_id_val if dep_id_val is not None else -1
                break
            elif (
                dep_lower in phong_hanh_chinh_aliases
            ):
                role = RoleEnum.ROLE_TRINH_THI_LE
                break
            elif dep_lower == DepartmentEnum.BANBIENTAP.value.strip().lower():
                role = RoleEnum.ROLE_XUAN_TOAN
                break

    # Lấy token từ request state
    token = getattr(req.state, "user_token", None)

    # Log chẩn đoán thông tin role/mapping trước khi tạo Employee
    try:
        pass
    except Exception as e:
        pass

    return await people_factory.create_employee(
        uow,
        role,
        current_profile=profile,
        head_dep_id=manager_dep_id,  # Sử dụng manager_dep_id thay vì head_dep_id
        dep_ids_of_current_user=dep_ids_of_current_user,
        token=token,
    )


class User:
    def __init__(self) -> None:
        pass
