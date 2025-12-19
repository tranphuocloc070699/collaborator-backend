# import pytest

# # path_root = Path(__file__).parents[2]
# # sys.path.append(str(path_root))
# from fastapi import status
# from httpx import AsyncClient
# from sqlalchemy.ext.asyncio import AsyncSession
# from cores.logger.logging import ApiLogger

# loi = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6NTAxLCJleHAiOjE3NjY1MzYyNDF9.jEqPbAjCuRf-PNHJu0sbREPf21cPh1D-GUP0104sJTA'
# do = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6MjU5LCJleHAiOjE3NjY1MjQ4ODF9.zdox34s_bYhV6tPbHXuUJNquvOwi3z4aDljWaojjp44'
# le = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6MjQyLCJleHAiOjE3NjY1MzYyODN9.ms2iY5n42cyWskNcOoHmpe47Md0NeoGSu__jfo0et2U'
# minhtrung = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6NCwiZXhwIjoxNzY2NTI1MTMzfQ.dBmqg7RRpw7DhLqe_uaFF6oiwbMJdvYkN5ZaaIh209I'


# class TestWorkflowCollaborator:
#     @pytest.mark.asyncio
#     @pytest.mark.parametrize('client,db_session,db_type', [('mysql', 'mysql', 'mysql')], indirect=True)
#     async def test_delete(self, client, db_session):
#         # Create necessary profiles first to avoid foreign key constraint issues
#         from app.modules.profile.domain.models import Profile
#         from app.modules.department.domain.models import Department
#         from app.modules.collaborator_type.domain.models import CollaboratorType


#         for user_name, user_id in users.items():
#             profile_id = profile_id_mapping.get(user_id, user_id)
#             # Check if profile with this composite key already exists
#             existing_profile = await db_session.get(Profile, (profile_id, user_id))
#             if not existing_profile:
#                 profile = Profile(id=profile_id, user_id=user_id, full_name=f"Test User {user_name}")
#                 db_session.add(profile)

#         # Also ensure profile with ID 1 exists for any system references
#         existing_profile_1 = await db_session.get(Profile, (1, 1))
#         if not existing_profile_1:
#             profile_1 = Profile(id=1, user_id=1, full_name="Test User admin")
#             db_session.add(profile_1)

#         await db_session.commit()

#         # Check if department with ID 1 already exists
#         existing_department = await db_session.get(Department, 1)
#         if not existing_department:
#             department = Department(id=1, name="Test Department")
#             db_session.add(department)
#             await db_session.commit()
#             await db_session.refresh(department)

#         # Check if collaborator type with ID 1 already exists
#         existing_collaborator_type = await db_session.get(CollaboratorType, 1)
#         if not existing_collaborator_type:
#             collaborator_type = CollaboratorType(id=1, type="Test Type")
#             db_session.add(collaborator_type)
#             await db_session.commit()
#             await db_session.refresh(collaborator_type)
#         data = {
#             "name": "string"
#         }
#         client.headers["user-id"] = "242"  # le user ID
#         response = await client.post("field-group/", json=data)
#         assert response.status_code == status.HTTP_201_CREATED

#         data = {
#             "field": "string",
#             "field_group_id": 1
#         }
#         client.headers["user-id"] = "242"  # le user ID
#         response = await client.post("collaborative-field/", json=data)
#         assert response.status_code == status.HTTP_201_CREATED

#         data = {
#             "content": "string"
#         }
#         client.headers["user-id"] = "242"  # le user ID
#         response = await client.post("collaborative-content/", json=data)
#         assert response.status_code == status.HTTP_201_CREATED

#         data = {
#             "mode": "string"
#         }
#         client.headers["user-id"] = "242"  # le user ID
#         response = await client.post("care-mode/", json=data)
#         assert response.status_code == status.HTTP_201_CREATED

#         data = {
#             "avatar": "string",
#             "title": "string",
#             "identification_card": "string",
#             "tax": "string",
#             "workplace": "string",
#             "full_name": "string",
#             "gender": 0,
#             "birth_day": "2024-01-30",
#             "resident": "string",
#             "phone": "string",
#             "email": "string",
#             "other_social": "string",
#             "pen_name": [
#                 "string"
#             ],
#             "cooperation_date": "2024-01-30",
#             'fields': [
#                 {
#                     "id": 1,
#                     "other_content": "string"
#                 }
#             ],
#             'contents': [
#                 {
#                     "id": 1,
#                     "other_content": "string"
#                 }
#             ],
#             'care_modes': [
#                 {
#                     "id": 1,
#                     "other_content": "string"
#                 }
#             ]
#         }
#         client.headers["user-id"] = "377"  # loi user ID
#         response = await client.post("collaborator/", json=data)
#         # Log response để debug
#
#         assert response.status_code == status.HTTP_201_CREATED

#         updated_data = {
#             "avatar": "string",
#             "title": "string",
#             "identification_card": "string",
#             "tax": "string",
#             "workplace": "string",
#             "full_name": "string",
#             "gender": 0,
#             "birth_day": "2024-01-30",
#             "resident": "string",
#             "phone": "string",
#             "email": "string",
#             "other_social": "string",
#             "pen_name": [
#                 "string"
#             ],
#             "cooperation_date": "2024-01-30",
#         }

#         """
#         ng đề xuất và các cấp ko thể gửi
#         trưởng phòng có thể gửi
#         """
#         await self.propose_tp(client, updated_data, cothegui=1)

#         """
#         ng đề xuất và các cấp ko thể gửi
#         lệ có thể gửi
#         """
#         await self.propose_le(client, updated_data, cothegui=1)

#         """
#         ng đề xuất và các cấp ko thể gửi
#         btt có thể duyệt
#         """
#         await self.propose_bbt(client, updated_data, cothegui=1)

#         """

#         """
#     async def co_the_quan_ly_tag(self, client, token):
#         data = [
#             {
#                 "field_id": 1,
#                 "other_content": "string"
#             }
#         ]
#         client.headers["user-id"] = "242"  # le user ID
#         response = await client.post("collaborator/1/fields", json=data)
#         assert response.status_code == status.HTTP_202_ACCEPTED
#         data = [1]
#         client.headers["user-id"] = "242"  # le user ID
#         response = await client.request("DELETE", "collaborator/1/fields", json=data)
#         assert response.status_code == status.HTTP_202_ACCEPTED

#         data = [
#             {
#                 "content_id": 1,
#                 "other_content": "string"
#             }
#         ]
#         client.headers["user-id"] = "242"  # le user ID
#         response = await client.post("collaborator/1/contents", json=data)
#         assert response.status_code == status.HTTP_202_ACCEPTED
#         data = [1]
#         client.headers["user-id"] = "242"  # le user ID
#         response = await client.request("DELETE", "collaborator/1/contents", json=data)
#         assert response.status_code == status.HTTP_202_ACCEPTED

#         data = [
#             {
#                 "care_mode_id": 1,
#                 "other_content": "string"
#             }
#         ]
#         client.headers["user-id"] = "242"  # le user ID
#         response = await client.post("collaborator/1/care-mode", json=data)
#         assert response.status_code == status.HTTP_202_ACCEPTED
#         data = [1]
#         client.headers["user-id"] = "242"  # le user ID
#         response = await client.request("DELETE", "collaborator/1/care-mode", json=data)
#         assert response.status_code == status.HTTP_202_ACCEPTED

#     async def loi_thay_trong_list_de_xuat(self, client, thay=1):
#         client.headers["user-id"] = "377"  # loi user ID
#         response = await client.get("collaborator/")
#         self.thay_trong_list_assert(thay, response)

#     async def do_thay_trong_list_de_xuat(self, client, thay=1):
#         client.headers["user-id"] = "259"  # do user ID
#         response = await client.get("collaborator/")
#         self.thay_trong_list_assert(thay, response)

#     async def le_thay_trong_list_de_xuat(self, client, thay=1):
#         client.headers["user-id"] = "242"  # le user ID
#         response = await client.get("collaborator/")
#         self.thay_trong_list_assert(thay, response)

#     async def bbt_thay_trong_list_de_xuat(self, client, thay=1):
#         client.headers["user-id"] = "4"  # minhtrung user ID
#         response = await client.get("collaborator/")
#         self.thay_trong_list_assert(thay, response)

#     def thay_trong_list_assert(self, thay, response):
#         if thay == 1:
#             assert response.json()["data"][0]
#         else:
#             assert response.json()["data"] == []

#     async def propose_loi(self, client, updated_data, cothegui=1, collaborator_id=1):
#         client.headers["user-id"] = "377"  # loi user ID
#         response = await client.patch(f"collaborator/{collaborator_id}", json=updated_data)
#         self.cothegui_asset_response(cothegui, response)

#     def cothegui_asset_response(self, cothegui, response):
#         if cothegui == 1:
#             assert response['status_code'] == status.HTTP_202_ACCEPTED
#         else:
#             assert response['status_code'] == status.HTTP_403_FORBIDDEN

#     async def propose_tp(self, client, updated_data, cothegui=1, collaborator_id=1):
#         client.headers["user-id"] = "259"  # do user ID
#         response = await client.patch(f'collaborator/{collaborator_id}', updated_data)
#         self.cothegui_asset_response(cothegui, response)

#     async def propose_le(self, client, updated_data, cothegui=1, collaborator_id=1):
#         client.headers["user-id"] = "242"  # le user ID
#         response = await client.patch(f'collaborator/{collaborator_id}', updated_data)
#         self.cothegui_asset_response(cothegui, response)

#     async def propose_bbt(self, client, updated_data, cothegui=1, collaborator_id=1):
#         client.headers["user-id"] = "4"  # minhtrung user ID
#         response = await client.patch(f'collaborator/{collaborator_id}', updated_data)
#         self.cothegui_asset_response(cothegui, response)

#     async def reject_le(self, client, updated_data, cothegui=1, collaborator_id=1):
#         client.headers["user-id"] = "242"  # le user ID
#         data = {
#             'reject_reason': 'thích thì từ chối'
#         }
#         response = await client.put(f'collaborator/{collaborator_id}/reject', data)
#         assert response['status_code'] == status.HTTP_202_ACCEPTED

#     async def assert_view(self, client, who, collaborator_id=1):
#         client.headers["user-id"] = str(who)
#         response = await client.get(f'collaborator/{collaborator_id}')
#         assert response['status_code'] == status.HTTP_200_OK

#     async def assert_update(self, client, who, collaborator_id=1, can=1):
#         data = {
#             "avatar": "string",
#             "title": "string loi",
#             # "department_id": 1,
#             # "position_id": 1,
#             "identification_card": "string",
#             "tax": "string",
#             "workplace": "string",
#             "full_name": "string",
#             "gender": 0,
#             "birth_day": "2024-01-30",
#             "resident": "string",
#             "phone": "string",
#             "email": "string",
#             "other_social": "string",
#             "pen_name": [
#                 "string"
#             ],
#             "cooperation_date": "2024-01-30",
#             'fields': [
#                 {
#                     "field_id": 1,
#                     "other_content": "string"
#                 }
#             ],
#             'contents': [
#                 {
#                     "content_id": 1,
#                     "other_content": "string"
#                 }
#             ],
#             'care_modes': [
#                 {
#                     "care_mode_id": 1,
#                     "other_content": "string"
#                 }
#             ]
#         }
#         client.headers["user-id"] = str(who)
#         response = await client.put(f'collaborator/{collaborator_id}')
#         if can == 1:
#             assert response['status_code'] == status.HTTP_202_ACCEPTED
#         else:
#             assert response['status_code'] == status.HTTP_403_FORBIDDEN


# @pytest.mark.parametrize(
#     'client_with_user,db_session',
#     [('mysql', 'mysql')],
#     indirect=True
# )
# class TestWorkflowCollaborator:
#     async def test_delete(
#         self,
#         client_with_user: AsyncClient,
#         db_session: AsyncSession
#     ) -> None:
#         # Tạo field group
#         data = {
#             "name": "string"
#         }
#         client_with_user.headers["user-id"] = "242"  # Le's user ID
#         response = await client_with_user.post("field-group/", json=data)
#
#         assert response.status_code == status.HTTP_201_CREATED

#         field_group_id = response.json()["data"]["id"]

#         # Tạo collaborative field
#         data = {
#             "field": "string",
#             "field_group_id": field_group_id
#         }
#         response = await client_with_user.post("collaborative-field/", json=data)
#
#         assert response.status_code == status.HTTP_201_CREATED

#         field_id = response.json()["data"]["id"]

#         # Tạo content
#         data = {
#             "content": "string"
#         }
#         response = await client_with_user.post("collaborative-content/", json=data)
#
#         assert response.status_code == status.HTTP_201_CREATED

#         content_id = response.json()["data"]["id"]

#         # Tạo care mode
#         data = {
#             "mode": "string"
#         }
#         response = await client_with_user.post("care-mode/", json=data)
#
#         assert response.status_code == status.HTTP_201_CREATED

#         care_mode_id = response.json()["data"]["id"]

#         # Tạo collaborator
#         client_with_user.headers["user-id"] = "377"  # Dang's user ID
#         data = {
#             "avatar": "string",
#             "title": "string",
#             "identification_card": "string",
#             "tax": "string",
#             "workplace": "string",
#             "full_name": "string",
#             "gender": 0,
#             "birth_day": "2024-01-30",
#             "resident": "string",
#             "phone": "string",
#             "email": "string",
#             "other_social": "string",
#             "pen_name": ["string"],
#             "cooperation_date": "2024-01-30",
#             "fields": [{"id": field_id}],
#             "contents": [{"id": content_id}],
#             "care_modes": [{"id": care_mode_id}]
#         }
#         response = await client_with_user.post("collaborator/", json=data)
#
#         assert response.status_code == status.HTTP_201_CREATED

#         collaborator_id = response.json()["data"]["id"]

#         # Xóa collaborator
#         response = await client_with_user.delete(f"collaborator/{collaborator_id}")
#
#         assert response.status_code == status.HTTP_200_OK
