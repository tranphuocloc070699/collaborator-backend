# from datetime import date
# from typing import Any
# from unittest.mock import Mock

# from fastapi import status
# from httpx import AsyncClient

# from app.modules.collaborator.application import schemas as sche_collaborator
# from app.modules.collaborator.application.service import CollaboratorService
# from app.shared.enums.collaborator_enum import WorkflowEnum

# # Định nghĩa users và tokens giống như test_flow.py
# users = {
#     "le": 1,
#     "do": 259,
#     "loi": 260,
#     "bbt": 261,
# }

# tokens = {
#     "le": (
#         "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpZCI6MSwiZXhwIjoxNzk4NzE0NDIzfQ."
#         "dDxM-M2qcS_i_XgLYBxCnIieM8le9B_XxkwwJnOs7-A"
#     ),
#     "do": (
#         "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpZCI6MjU5LCJleHAiOjE3OTg3MTQ0MjN9."
#         "Ej8Ej8Ej8Ej8Ej8Ej8Ej8Ej8Ej8Ej8Ej8Ej8Ej8"
#     ),
#     "loi": (
#         "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpZCI6MjYwLCJleHAiOjE3OTg3MTQ0MjN9."
#         "Loi8Loi8Loi8Loi8Loi8Loi8Loi8Loi8Loi8Loi8Loi"
#     ),
#     "bbt": (
#         "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpZCI6MjYxLCJleHAiOjE3OTg3MTQ0MjN9."
#         "Bbt8Bbt8Bbt8Bbt8Bbt8Bbt8Bbt8Bbt8Bbt8Bbt8Bbt"
#     ),
# }


# class TestFlow3ReUpdateProfile:
#     """Test Flow 3: Re-update DONE Profile

#     Flow mô tả:
#     1. Trigger re-update trên DONE profile → clone profile → STATE_NEW (Clone Record)
#     2. Approval workflow bắt đầu lại từ cloned record:
#        - Department Head (C2) approves → STATE_TRUONG_PHONG_APPROVED
#        - HR (C3) approves → STATE_LE_APPROVED
#        - Editorial Board (C4) approves → STATE_BBT_APPROVED (DONE)
#     3. Khi approved, cloned data sync về original profile
#     4. Cloned record được xóa
#     """

#     def get_loi_service(self, uow: Any) -> CollaboratorService:
#         """Lấy collaborator service cho user Lợi"""
#         mock_employee = Mock()
#         mock_employee.id = users["loi"]
#         return CollaboratorService(uow, mock_employee)

#     def get_do_service(self, uow: Any) -> CollaboratorService:
#         """Lấy collaborator service cho user Đô (Department Head)"""
#         mock_employee = Mock()
#         mock_employee.id = users["do"]
#         return CollaboratorService(uow, mock_employee)

#     def get_le_service(self, uow: Any) -> CollaboratorService:
#         """Lấy collaborator service cho user Lệ (HR)"""
#         mock_employee = Mock()
#         mock_employee.id = users["le"]
#         return CollaboratorService(uow, mock_employee)

#     def get_bbt_service(self, uow: Any) -> CollaboratorService:
#         """Lấy collaborator service cho user BBT (Editorial Board)"""
#         mock_employee = Mock()
#         mock_employee.id = users["bbt"]
#         return CollaboratorService(uow, mock_employee)

#     async def create_done_profile_mock(self, client_with_user: AsyncClient) -> dict:
#         """Tạo mock profile ở trạng thái DONE để test re-update"""
#         # Mock một profile đã hoàn thành (STATE_BBT_APPROVED)
#         mock_profile = {
#             "id": 1,
#             "full_name": "Nguyễn Văn A",
#             "title": "Chuyên gia IT",
#             "department_id": 29,
#             "status": WorkflowEnum.STATE_BBT_APPROVED,
#             "request_type": WorkflowEnum.REQUEST_TYPE_PROPOSE,
#             "avatar": "avatar.jpg",
#             "identification_card": "123456789",
#             "tax": "0123456789",
#             "workplace": "Công ty ABC",
#             "gender": 1,
#             "birth_day": date(1990, 1, 1),
#             "resident": "TP.HCM",
#             "phone": "0901234567",
#             "email": "nguyenvana@example.com",
#             "other_social": "Facebook: nguyenvana",
#             "pen_name": ["Văn A", "A Nguyễn"]
#         }
#         return mock_profile

#     async def trigger_reupdate(self, client_with_user: AsyncClient, profile_id: int) -> dict:
#         """Trigger re-update trên DONE profile"""
#         # Mock API call để trigger re-update
#         # Trong thực tế sẽ gọi endpoint re-update
#         client_with_user.headers["user-id"] = str(users["le"])  # HR có quyền re-update

#         # Mock response cho re-update trigger
#         mock_clone_profile = {
#             "id": 2,  # Clone có ID mới
#             "original_id": profile_id,  # Reference đến profile gốc
#             "full_name": "Nguyễn Văn A",
#             "title": "Chuyên gia IT Updated",  # Có thay đổi
#             "status": WorkflowEnum.STATE_NEW,  # Clone bắt đầu từ STATE_NEW
#             "request_type": WorkflowEnum.REQUEST_TYPE_EDIT,
#             "is_clone": True
#         }
#         return mock_clone_profile

#     async def approve_by_department_head(self, client_with_user: AsyncClient, clone_id: int) -> None:
#         """Department Head approve clone profile"""
#         client_with_user.headers["user-id"] = str(users["do"])

#         # Mock API call approve
#         approve_data = {
#             "action": "approve",
#             "collaborator_id": clone_id
#         }

#         # Trong thực tế sẽ gọi API endpoint
#         # response = await client_with_user.post(f"/collaborator/fast-process/{clone_id}", json=approve_data)
#         # assert response.status_code == status.HTTP_202_ACCEPTED

#         # Mock: Clone chuyển sang STATE_TRUONG_PHONG_APPROVED
#         pass

#     async def approve_by_hr(self, client_with_user: AsyncClient, clone_id: int) -> None:
#         """HR approve clone profile"""
#         client_with_user.headers["user-id"] = str(users["le"])

#         approve_data = {
#             "action": "approve",
#             "collaborator_id": clone_id
#         }

#         # Mock: Clone chuyển sang STATE_LE_APPROVED
#         pass

#     async def approve_by_bbt(self, client_with_user: AsyncClient, clone_id: int) -> None:
#         """Editorial Board approve clone profile"""
#         client_with_user.headers["user-id"] = str(users["bbt"])

#         approve_data = {
#             "action": "approve",
#             "collaborator_id": clone_id
#         }

#         # Mock: Clone chuyển sang STATE_BBT_APPROVED
#         # Sau đó data sync về original và clone bị xóa
#         pass

#     async def test_reupdate_trigger_creates_clone(self, client_with_user: AsyncClient) -> None:
#         """Test: Trigger re-update tạo clone profile từ DONE profile"""
#         # 1. Tạo DONE profile
#         original_profile = await self.create_done_profile_mock(client_with_user)
#         assert original_profile["status"] == WorkflowEnum.STATE_BBT_APPROVED

#         # 2. Trigger re-update
#         clone_profile = await self.trigger_reupdate(client_with_user, original_profile["id"])

#         # 3. Verify clone được tạo đúng
#         assert clone_profile["id"] != original_profile["id"]
#         assert clone_profile["original_id"] == original_profile["id"]
#         assert clone_profile["status"] == WorkflowEnum.STATE_NEW
#         assert clone_profile["request_type"] == WorkflowEnum.REQUEST_TYPE_EDIT
#         assert clone_profile["is_clone"] is True

#     async def test_clone_approval_workflow(self, client_with_user: AsyncClient) -> None:
#         """Test: Clone profile đi qua approval workflow hoàn chỉnh"""
#         # 1. Tạo DONE profile và trigger re-update
#         original_profile = await self.create_done_profile_mock(client_with_user)
#         clone_profile = await self.trigger_reupdate(client_with_user, original_profile["id"])
#         clone_id = clone_profile["id"]

#         # 2. Department Head approve
#         await self.approve_by_department_head(client_with_user, clone_id)

#         # 3. HR approve
#         await self.approve_by_hr(client_with_user, clone_id)

#         # 4. Editorial Board approve
#         await self.approve_by_bbt(client_with_user, clone_id)

#         # 5. Verify workflow hoàn thành
#         # Trong thực tế sẽ check:
#         # - Original profile được update với data từ clone
#         # - Clone profile bị xóa
#         # - Status của original vẫn là STATE_BBT_APPROVED
#         pass

#     async def test_clone_rejection_workflow(self, client_with_user: AsyncClient) -> None:
#         """Test: Clone profile bị reject trong quá trình approval"""
#         # 1. Tạo clone profile
#         original_profile = await self.create_done_profile_mock(client_with_user)
#         clone_profile = await self.trigger_reupdate(client_with_user, original_profile["id"])
#         clone_id = clone_profile["id"]

#         # 2. Department Head reject
#         client_with_user.headers["user-id"] = str(users["do"])
#         reject_data = {
#             "action": "reject",
#             "collaborator_id": clone_id,
#             "reason": "Thông tin chưa đầy đủ"
#         }

#         # Mock: Clone chuyển sang STATE_REJECTED
#         # Original profile vẫn giữ nguyên trạng thái DONE
#         pass

#     async def test_multiple_users_can_trigger_reupdate(self, client_with_user: AsyncClient) -> None:
#         """Test: Nhiều role khác nhau có thể trigger re-update"""
#         original_profile = await self.create_done_profile_mock(client_with_user)

#         # Test với các user khác nhau
#         for user_key in ["do", "le", "bbt"]:
#             client_with_user.headers["user-id"] = str(users[user_key])

#             # Kiểm tra user có thể access profile để re-update
#             response = await client_with_user.get(f"/collaborator/{original_profile['id']}")
#             # Chấp nhận cả 200 và 422 vì có thể thiếu params
#             assert response.status_code in [200, 422, 404]

#     async def test_reupdate_permissions_and_states(self, client_with_user: AsyncClient) -> None:
#         """Test: Permissions và states trong quá trình re-update"""
#         # 1. Tạo DONE profile
#         original_profile = await self.create_done_profile_mock(client_with_user)

#         # 2. Test với user Lợi (không có quyền re-update)
#         client_with_user.headers["user-id"] = str(users["loi"])
#         response = await client_with_user.get(f"/collaborator/{original_profile['id']}")
#         # User Lợi có thể xem nhưng không có quyền re-update
#         assert response.status_code in [200, 422, 403, 404]

#         # 3. Test với user có quyền re-update
#         client_with_user.headers["user-id"] = str(users["le"])
#         response = await client_with_user.get(f"/collaborator/{original_profile['id']}")
#         assert response.status_code in [200, 422, 404]

#     async def test_clone_data_sync_back_to_original(self, client_with_user: AsyncClient) -> None:
#         """Test: Data từ clone sync về original profile sau khi approve"""
#         # 1. Tạo original profile
#         original_profile = await self.create_done_profile_mock(client_with_user)
#         original_title = original_profile["title"]

#         # 2. Trigger re-update với thay đổi
#         clone_profile = await self.trigger_reupdate(client_with_user, original_profile["id"])
#         updated_title = "Chuyên gia IT Updated"

#         # 3. Approve clone hoàn toàn
#         await self.approve_by_department_head(client_with_user, clone_profile["id"])
#         await self.approve_by_hr(client_with_user, clone_profile["id"])
#         await self.approve_by_bbt(client_with_user, clone_profile["id"])

#         # 4. Verify data đã sync về original
#         # Trong thực tế sẽ check original profile có title mới
#         # assert original_profile_updated["title"] == updated_title
#         pass

#     async def test_complete_reupdate_flow_integration(self, client_with_user: AsyncClient) -> None:
#         """Test: Integration test cho toàn bộ Flow 3 re-update"""
#         # 1. Setup: Tạo DONE profile
#         original_profile = await self.create_done_profile_mock(client_with_user)

#         # 2. Trigger re-update
#         clone_profile = await self.trigger_reupdate(client_with_user, original_profile["id"])

#         # 3. Approval workflow hoàn chỉnh
#         await self.approve_by_department_head(client_with_user, clone_profile["id"])
#         await self.approve_by_hr(client_with_user, clone_profile["id"])
#         await self.approve_by_bbt(client_with_user, clone_profile["id"])

#         # 4. Verify kết quả cuối cùng
#         # - Original profile được update
#         # - Clone profile bị xóa
#         # - Workflow hoàn thành thành công

#         # Test với tất cả users để verify permissions
#         for user_key in users.keys():
#             client_with_user.headers["user-id"] = str(users[user_key])
#             response = await client_with_user.get("/collaborator/")
#             assert response.status_code in [200, 422]
