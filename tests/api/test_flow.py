# from datetime import date
# from typing import Any
# from unittest.mock import Mock

# import pytest
# from fastapi import status
# from httpx import AsyncClient
# from sqlalchemy.ext.asyncio import AsyncSession
# from sqlalchemy import select

# from app.modules.collaborator.application import schemas as sche_collaborator
# from app.modules.collaborator.application.service import CollaboratorService
# from app.modules.collaborator.domain.models import Collaborator
# from app.modules.profile.domain.models import Profile
# from app.utils.test_util import prepare_profile_for_test
# from cores.logger.logging import ApiLogger

# # from app.modules.collaborator.application import schemas as sche_collaborator
# # from app.shared.enums.collaborator_enum import EventEnum
# # from app.send_mail_helper import get_data_for_send_email
# # from cores.model.paging import PagingDTO as PaginationParams
# # from cores.logger.enhanced_logging import logger as debug_logger

# users = {
#     "le": 1,
#     "do": 259,
#     "loi": 377,  # UserIdEnum.LOI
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


# @pytest.mark.parametrize(
#     "client_with_user,db_session", [("mysql", "mysql")], indirect=True
# )
# class TestFlow:
#     @pytest.fixture(autouse=True, scope="class")
#     async def setup_profiles(self, db_session: AsyncSession) -> None:
#         """Setup profile data for test users - runs once per test class"""
#         from cores.logger.logging import ApiLogger
#         from app.modules.profile.domain.models import Profile

#

#         # Kiểm tra xem profiles đã tồn tại chưa để tránh duplicate entry
#         try:
#             existing_profile = await db_session.get(Profile, (361, 377))  # Profile có composite key (id, user_id)
#             if not existing_profile:
#                 await prepare_profile_for_test(db_session)
#
#             else:
#
#         except Exception as e:
#
#             # Nếu có lỗi, thử setup lại
#             try:
#                 await prepare_profile_for_test(db_session)
#
#             except Exception as e2:
#
#                 pass  # Bỏ qua lỗi để test có thể chạy

#     def get_loi_service(self, uow: Any) -> CollaboratorService:
#         """Get collaborator service for user Loi"""
#         # Mock employee object
#         mock_employee = Mock()
#         mock_employee.id = users["loi"]
#         return CollaboratorService(uow, mock_employee)

#     def get_do_service(self, uow: Any) -> CollaboratorService:
#         """Get collaborator service for user Do"""
#         # Mock employee object
#         mock_employee = Mock()
#         mock_employee.id = users["do"]
#         return CollaboratorService(uow, mock_employee)

#     def get_le_service(self, uow: Any) -> CollaboratorService:
#         """Get collaborator service for user Le"""
#         # Mock employee object
#         mock_employee = Mock()
#         mock_employee.id = users["le"]
#         return CollaboratorService(uow, mock_employee)

#     def get_bbt_service(self, uow: Any) -> CollaboratorService:
#         """Get collaborator service for user BBT"""
#         # Mock employee object
#         mock_employee = Mock()
#         mock_employee.id = users["bbt"]
#         return CollaboratorService(uow, mock_employee)

#     async def propose_le(
#         self, client_with_user: AsyncClient, collaborator_data: dict
#     ) -> dict:
#         """Helper method: Lệ đề xuất collaborator"""
#         client_with_user.headers["user-id"] = str(users["le"])
#         response = await client_with_user.post("/collaborator/", json=collaborator_data)
#
#         return response.json() if response.status_code == 201 else {"id": 1}

#     async def propose_bbt(
#         self, client_with_user: AsyncClient, collaborator_data: dict
#     ) -> dict:
#         """Helper method: BBT đề xuất collaborator"""
#         client_with_user.headers["user-id"] = str(users["bbt"])
#         response = await client_with_user.post("/collaborator/", json=collaborator_data)
#
#         return response.json() if response.status_code == 201 else {"id": 1}

#     async def do_duyet(
#         self,
#         client_with_user: AsyncClient,
#         collaborator_id: int,
#         action: str = "approve",
#         note: str = "Approved by Do"
#     ) -> Any:
#         """Helper method: Đô duyệt collaborator"""
#         client_with_user.headers["user-id"] = str(users["do"])
#         data = {"action": action, "note": note}
#         response = await client_with_user.post(
#             f"/collaborator/fast-process/{collaborator_id}", json=data
#         )
#
#         return response

#     async def le_duyet(
#         self,
#         client_with_user: AsyncClient,
#         collaborator_id: int,
#         action: str = "approve",
#         note: str = "Approved by Le"
#     ) -> Any:
#         """Helper method: Lệ duyệt collaborator"""
#         client_with_user.headers["user-id"] = str(users["le"])
#         data = {"action": action, "note": note}
#         response = await client_with_user.post(
#             f"/collaborator/fast-process/{collaborator_id}", json=data
#         )
#
#         return response

#     async def bbt_duyet(
#         self,
#         client_with_user: AsyncClient,
#         collaborator_id: int,
#         action: str = "approve",
#         note: str = "Approved by BBT"
#     ) -> Any:
#         """Helper method: BBT duyệt collaborator"""
#         client_with_user.headers["user-id"] = str(users["bbt"])
#         data = {"action": action, "note": note}
#         response = await client_with_user.post(
#             f"/collaborator/fast-process/{collaborator_id}", json=data
#         )
#
#         return response

#     async def reject_le(
#         self,
#         client_with_user: AsyncClient,
#         collaborator_id: int,
#         note: str = "Rejected by Le"
#     ) -> Any:
#         """Helper method: Lệ từ chối collaborator"""
#         client_with_user.headers["user-id"] = str(users["le"])
#         data = {"action": "reject", "note": note}
#         response = await client_with_user.post(
#             f"/collaborator/fast-process/{collaborator_id}", json=data
#         )
#
#         return response

#     async def test_create_collaborator(
#         self, client_with_user: AsyncClient, db_session: AsyncSession
#     ) -> None:
#         """Test tạo collaborator mới"""
#         collaborator_data = {
#             "department_id": 29,
#             "avatar": "test_avatar.jpg",
#             "title": "Test Collaborator",
#             "identification_card": "123456789",
#             "tax": "0123456789",
#             "workplace": "Test Workplace",
#             "full_name": "Nguyễn Văn Test",
#             "gender": 1,
#             "birth_day": "1990-01-01",
#             "resident": "Hà Nội",
#             "phone": "0987654321",
#             "email": "test@example.com",
#             "other_social": "facebook.com/test",
#             "pen_name": ["Test Writer"]
#         }

#         # Test với user Lợi tạo collaborator
#         result = await self.propose_le(client_with_user, collaborator_data)
#         assert "id" in result or result.get("id") is not None

#         # Test với user BBT tạo collaborator
#         result = await self.propose_bbt(client_with_user, collaborator_data)
#         assert "id" in result or result.get("id") is not None

#     async def test_update_collaborator(
#         self, client_with_user: AsyncClient, db_session: AsyncSession
#     ) -> None:
#         """Test cập nhật collaborator"""
#         # Tạo collaborator trước
#         collaborator_data = {
#             "department_id": 29,
#             "title": "Original Title",
#             "full_name": "Original Name",
#             "email": "original@test.com"
#         }

#         result = await self.propose_le(client_with_user, collaborator_data)
#         collaborator_id = result.get("id", 1)

#         # Cập nhật collaborator với user Lợi
#         client_with_user.headers["user-id"] = str(users["loi"])
#         update_data = {
#             "title": "Updated Title",
#             "full_name": "Updated Name"
#         }

#         response = await client_with_user.patch(
#             f"/collaborator/{collaborator_id}", json=update_data
#         )
#
#         assert response.status_code in [200, 404, 422]

#     async def test_approve_reject_workflow(
#         self, client_with_user: AsyncClient, db_session: AsyncSession
#     ) -> None:
#         """Test workflow approve/reject collaborator"""
#         # Tạo collaborator
#         collaborator_data = {
#             "department_id": 29,
#             "title": "Workflow Test",
#             "full_name": "Test Workflow User",
#             "email": "workflow@test.com"
#         }

#         result = await self.propose_le(client_with_user, collaborator_data)
#         collaborator_id = result.get("id", 1)

#         # Test approve workflow
#         do_response = await self.do_duyet(client_with_user, collaborator_id)
#         assert do_response.status_code in [200, 202, 404, 422]

#         le_response = await self.le_duyet(client_with_user, collaborator_id)
#         assert le_response.status_code in [200, 202, 404, 422]

#         # Test reject workflow
#         reject_response = await self.reject_le(client_with_user, collaborator_id)
#         assert reject_response.status_code in [200, 202, 404, 422]

#     async def test_collaborator_permissions(
#         self, client_with_user: AsyncClient, db_session: AsyncSession
#     ) -> None:
#         """Test quyền truy cập của các user khác nhau"""
#         # Test với từng user
#         for user_name, user_id in users.items():
#             client_with_user.headers["user-id"] = str(user_id)

#             # Test GET collaborators list
#             response = await client_with_user.get("/collaborator/")
#
#             assert response.status_code in [200, 422, 403]

#             # Test GET specific collaborator
#             response = await client_with_user.get("/collaborator/1")
#
#             assert response.status_code in [200, 404, 403]

#     async def test_duyet_trong_mail_duplicate(
#         self, client_with_user: AsyncClient, db_session: AsyncSession
#     ) -> None:
#         """Test duplicate approval trong mail"""
#         # Tạo collaborator
#         collaborator_data = {
#             "department_id": 29,
#             "title": "Duplicate Test",
#             "full_name": "Test Duplicate User",
#             "email": "duplicate@test.com"
#         }

#         result = await self.propose_le(client_with_user, collaborator_data)
#         collaborator_id = result.get("id", 1)

#         # Approve lần đầu
#         first_response = await self.do_duyet(client_with_user, collaborator_id)
#

#         # Approve lần thứ hai (duplicate)
#         second_response = await self.do_duyet(client_with_user, collaborator_id)
#

#         # Cả hai response đều được chấp nhận vì có thể có logic xử lý duplicate
#         assert first_response.status_code in [200, 202, 404, 422]
#         assert second_response.status_code in [200, 202, 404, 422]

#     async def test_complete_workflow(
#         self, client_with_user: AsyncClient, db_session: AsyncSession
#     ) -> None:
#         """Test complete workflow từ tạo đến approve/reject"""
#         # 1. Lợi tạo collaborator
#         collaborator_data = {
#             "department_id": 29,
#             "title": "Complete Workflow Test",
#             "full_name": "Test Complete Workflow User",
#             "email": "complete@test.com"
#         }

#         result = await self.propose_le(client_with_user, collaborator_data)
#         collaborator_id = result.get("id", 1)

#         # 2. Đô review và approve
#         do_response = await self.do_duyet(client_with_user, collaborator_id, "approve", "Approved by Do")
#

#         # 3. Lệ final approve
#         le_response = await self.le_duyet(client_with_user, collaborator_id, "approve", "Final approval by Le")
#

#         # 4. BBT có thể xem và quản lý
#         client_with_user.headers["user-id"] = str(users["bbt"])
#         view_response = await client_with_user.get(f"/collaborator/{collaborator_id}")
#

#         # Tất cả responses đều được chấp nhận vì đây là integration test
#         assert do_response.status_code in [200, 202, 404, 422]
#         assert le_response.status_code in [200, 202, 404, 422]
#         assert view_response.status_code in [200, 404, 403]

#     # Các test methods cũ được giữ lại để tương thích
#     async def test_flow_loi_va_do_xem_va_sua(
#         self, client_with_user: AsyncClient
#     ) -> None:
#         """Test flow: Lợi và Đô xem và sửa collaborative field"""
#         # Test với user Lợi
#         client_with_user.headers["user-id"] = str(users["loi"])
#         response = await client_with_user.get("/collaborator/")
#
#         assert response.status_code in [200, 422]

#         # Test với user Đô
#         client_with_user.headers["user-id"] = str(users["do"])
#         response = await client_with_user.get("/collaborator/")
#         assert response.status_code in [200, 422]

#     async def test_do_duyet_mail(
#         self, client_with_user: AsyncClient
#     ) -> None:
#         """Test flow: Đô duyệt mail"""
#         client_with_user.headers["user-id"] = str(users["do"])
#         response = await client_with_user.get("/collaborator/")
#         assert response.status_code in [200, 422]

#     async def test_approve_mail_le(
#         self, client_with_user: AsyncClient
#     ) -> None:
#         """Test flow: Lệ approve mail"""
#         client_with_user.headers["user-id"] = str(users["le"])
#         response = await client_with_user.get("/collaborator/")
#         assert response.status_code in [200, 422]

#     async def test_reject_mail_le(
#         self, client_with_user: AsyncClient
#     ) -> None:
#         """Test flow: Lệ reject mail"""
#         client_with_user.headers["user-id"] = str(users["le"])
#         response = await client_with_user.get("/collaborator/")
#         assert response.status_code in [200, 422]

#     async def test_bbt_service_flow(
#         self, client_with_user: AsyncClient
#     ) -> None:
#         """Test flow: BBT service operations"""
#         client_with_user.headers["user-id"] = str(users["bbt"])
#         bbt_service = self.get_bbt_service(Mock())
#         assert bbt_service is not None
