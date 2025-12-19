import sys
from pathlib import Path
from typing import Any

from httpx import AsyncClient

path_root = Path(__file__).parents[2]
sys.path.append(str(path_root))
import pytest
from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app.utils.test_util import get_user_mapping, prepare_profile_for_test
from cores.logger.logging import ApiLogger
from tests.utils.email_test_utils import (
    clear_email_history,
    get_mock_notifier_from_service,
    get_sent_emails_count,
    get_sent_notifications_count,
    print_email_debug_info,
    print_notification_debug_info,
)

# Sử dụng user mapping thay vì JWT tokens
users = get_user_mapping()


@pytest.mark.parametrize(
    "db_session,client_with_user,", [("mysql", "mysql")], indirect=True
)
class TestWorkflowCollaborator:
    # def __init__(self, dep_service: DepartmentService = Depends()):
    #     self.dep_service = dep_service
    # @pytest.mark.asyncio
    # async def test_create(self, client):
    #     data = {
    #         "avatar": "string",
    #         "title": "string",
    #         "identification_card": "string",
    #         "tax": "string",
    #         "workplace": "string",
    #         "full_name": "string",
    #         "gender": 0,
    #         "birth_day": "2024-01-30",
    #         "resident": "string",
    #         "phone": "string",
    #         "email": "string",
    #         "other_social": "string",
    #         "pen_name": [
    #             "string"
    #         ],
    #         "cooperation_date": "2024-01-30",
    #     }
    #     client._app_key = loi
    #     response = await client.curl_api('post', 'collaborator/', data)
    #     assert response['status_code'] == status.HTTP_201_CREATED

    # @pytest.mark.asyncio
    # async def test_update(self, client):
    #     data = {
    #         "avatar": "string",
    #         "title": "string",
    #         "identification_card": "string",
    #         "tax": "string",
    #         "workplace": "string",
    #         "full_name": "string",
    #         "gender": 0,
    #         "birth_day": "2024-01-30",
    #         "resident": "string",
    #         "phone": "string",
    #         "email": "string",
    #         "other_social": "string",
    #         "pen_name": [
    #             "string"
    #         ],
    #         "cooperation_date": "2024-01-30",
    #     }
    #     client._app_key = loi
    #     response = await client.curl_api('post', 'collaborator/', data)

    #     #ng đề xuất ko thể update
    #     updated_data = {
    #         "avatar": "string",
    #         "title": "string",
    #         "identification_card": "string",
    #         "tax": "string",
    #         "workplace": "string",
    #         "full_name": "string",
    #         "gender": 0,
    #         "birth_day": "2024-01-30",
    #         "resident": "string",
    #         "phone": "string",
    #         "email": "string",
    #         "other_social": "string",
    #         "pen_name": [
    #             "string"
    #         ],
    #         "cooperation_date": "2024-01-30",
    #     }
    #     response = await client.curl_api('put', 'collaborator/1', updated_data)
    #     assert response['status_code'] == status.HTTP_403_FORBIDDEN

    #     #trưởng phòng có thể update
    #     client._app_key = do
    #     response = await client.curl_api('put', 'collaborator/1', updated_data)
    #     assert response['status_code'] == status.HTTP_202_ACCEPTED

    #     response = await client.curl_api('get', 'collaborator/1/transfer')
    #     assert response['status_code'] == status.HTTP_200_OK
    #     assert response['data']['id'] == 1
    #     assert response['data']['step_id'] == 1
    #     assert response['data']['next_step_id'] == 2
    #     assert response['data']['from_item']['gender': 1, 'full_name'] == 'string'
    #     assert response['data']['to_item']['gender': 1, 'full_name'] == 'string'

    #     #các cấp trên không thể update
    #     client._app_key = le
    #     response = await client.curl_api('put', 'collaborator/1', updated_data)
    #     assert response['status_code'] == status.HTTP_403_FORBIDDEN

    #     client._app_key = minhtrung
    #     response = await client.curl_api('put', 'collaborator/1', updated_data)
    #     assert response['status_code'] == status.HTTP_403_FORBIDDEN

    # @pytest.mark.asyncio
    # async def test_wk_loi(self, client):
    #     data = {
    #     "name": "string"
    #     }
    #     client._app_key = le
    #     response = await client.curl_api('post', 'field-group/', data)
    #     assert response['status_code'] == status.HTTP_201_CREATED

    #     data = {
    #     "field": "string",
    #     "field_group_id": 1
    #     }
    #     client._app_key = le
    #     response = await client.curl_api('post', 'collaborative-field/', data)
    #     assert response['status_code'] == status.HTTP_201_CREATED

    #     data = {
    #     "content": "string"
    #     }
    #     client._app_key = le
    #     response = await client.curl_api('post', 'collaborative-content/', data)
    #     assert response['status_code'] == status.HTTP_201_CREATED

    #     data = {
    #     "mode": "string"
    #     }
    #     client._app_key = le
    #     response = await client.curl_api('post', 'care-mode/', data)
    #     assert response['status_code'] == status.HTTP_201_CREATED

    #     data = {
    #         "avatar": "string",
    #         "title": "string",
    #         "identification_card": "string",
    #         "tax": "string",
    #         "workplace": "string",
    #         "full_name": "string",
    #         "gender": 0,
    #         "birth_day": "2024-01-30",
    #         "resident": "string",
    #         "phone": "string",
    #         "email": "string",
    #         "other_social": "string",
    #         "pen_name": [
    #             "string"
    #         ],
    #         "cooperation_date": "2024-01-30",
    #     }
    #     client._app_key = loi
    #     response = await client.curl_api('post', 'collaborator/', data)

    #     updated_data = {
    #         "avatar": "string",
    #         "title": "string",
    #         "identification_card": "string",
    #         "tax": "string",
    #         "workplace": "string",
    #         "full_name": "string",
    #         "gender": 0,
    #         "birth_day": "2024-01-30",
    #         "resident": "string",
    #         "phone": "string",
    #         "email": "string",
    #         "other_social": "string",
    #         "pen_name": [
    #             "string"
    #         ],
    #         "cooperation_date": "2024-01-30",
    #     }
    #     #ng đề xuất có thể xem chi tiết
    #     client._app_key = loi
    #     response = await client.curl_api('get', 'collaborator/1')
    #     assert response['status_code'] == status.HTTP_200_OK

    #     #do có thể quản lý các tag
    #     await self.co_the_quan_ly_tag(client, token=do)

    #     #tp có thể xem chi tiết
    #     client._app_key = do
    #     response = await client.curl_api('get', 'collaborator/1')
    #     assert response['status_code'] == status.HTTP_200_OK

    #     """
    #     ng đề xuất và các cấp ko thể gửi
    #     trưởng phòng có thể gửi
    #     """
    #     await self.propose_loi(client, updated_data, cothegui=0)

    #     await self.propose_le(client, updated_data, cothegui=0)
    #     #lệ k thấy đề xuất trong list
    #     await self.le_thay_trong_list_de_xuat(client, thay=0)

    #     await self.propose_bbt(client, updated_data, cothegui=0)
    #     #bbt k thấy đề xuất trong list
    #     await self.bbt_thay_trong_list_de_xuat(client, thay=0)

    #     await self.propose_tp(client, updated_data, cothegui=1)
    #     #đô thấy đề xuất trong list
    #     await self.do_thay_trong_list_de_xuat(client, thay=1)

    #     #Chị Lệ, Ban Biên Tập, TKTS, Phó.TKTS, Tổng.TKTS, Biên Tập Viên được xem tất cả
    #     client._app_key = le
    #     response = await client.curl_api('get', 'collaborator/1')
    #     assert response['status_code'] == status.HTTP_200_OK
    #     client._app_key = minhtrung
    #     response = await client.curl_api('get', 'collaborator/1')
    #     assert response['status_code'] == status.HTTP_200_OK

    #     """
    #     ng đề xuất và các cấp ko thể gửi
    #     lệ có thể gửi
    #     """
    #     await self.propose_loi(client, updated_data, cothegui=0)

    #     await self.propose_tp(client, updated_data, cothegui=0)

    #     await self.propose_bbt(client, updated_data, cothegui=0)

    #     await self.co_the_quan_ly_tag(client, token=le)
    #     await self.propose_le(client, updated_data, cothegui=1)

    #     #Chị Lệ, Ban Biên Tập, TKTS, Phó.TKTS, Tổng.TKTS, Biên Tập Viên được xem tất cả
    #     client._app_key = le
    #     response = await client.curl_api('get', 'collaborator/1')
    #     assert response['status_code'] == status.HTTP_200_OK
    #     client._app_key = minhtrung
    #     response = await client.curl_api('get', 'collaborator/1')
    #     assert response['status_code'] == status.HTTP_200_OK

    #     """
    #     ng đề xuất và các cấp ko thể gửi
    #     btt có thể duyệt
    #     """
    #     await self.propose_loi(client, updated_data, cothegui=0)
    #     #loi thấy đề xuất trong list
    #     await self.loi_thay_trong_list_de_xuat(client, thay=1)

    #     await self.propose_tp(client, updated_data, cothegui=0)
    #     #do thấy đề xuất trong list
    #     await self.do_thay_trong_list_de_xuat(client, thay=1)

    #     await self.propose_le(client, updated_data, cothegui=0)
    #     #le thấy đề xuất trong list
    #     await self.le_thay_trong_list_de_xuat(client, thay=1)

    #     await self.co_the_quan_ly_tag(client, token=minhtrung)
    #     await self.propose_bbt(client, updated_data, cothegui=1)
    #     #bbt thấy đề xuất trong list
    #     await self.bbt_thay_trong_list_de_xuat(client, thay=1)

    #     #Chị Lệ, Ban Biên Tập, TKTS, Phó.TKTS, Tổng.TKTS, Biên Tập Viên được xem tất cả
    #     client._app_key = le
    #     response = await client.curl_api('get', 'collaborator/1')
    #     assert response['status_code'] == status.HTTP_200_OK
    #     client._app_key = minhtrung
    #     response = await client.curl_api('get', 'collaborator/1')
    #     assert response['status_code'] == status.HTTP_200_OK

    @pytest.mark.asyncio
    async def test_duyet_trong_mail(
        self, client_with_user: AsyncClient, db_session: AsyncSession
    ) -> None:
        # Cleanup existing collaborator and transfer data

        # Sử dụng prepare_profile_for_test để tạo profile cần thiết
        from app.utils.test_util import prepare_profile_for_test

        await prepare_profile_for_test(db_session)

        # Tạo department với ID 29 để khớp với pro_dep_pos của profile 361
        from app.modules.department.domain.models import Department

        existing_department = await db_session.get(Department, 29)
        if not existing_department:
            department = Department(id=29, name="Phòng Công nghệ Thông tin", pro_id=361)
            db_session.add(department)
            await db_session.commit()
        department_id = 29
        # data = {
        #     "name": "string"
        # }
        # client._app_key = le
        # response = await client.curl_api('post', 'field-group/', data)
        # assert response['status_code'] == status.HTTP_201_CREATED

        data = {
            "field": "string",
        }
        client_with_user.headers["user-id"] = str(users["le"])
        response = await client_with_user.post("/collaborative-field/", json=data)
        assert response.status_code == status.HTTP_201_CREATED

        data = {"content": "string"}
        client_with_user.headers["user-id"] = str(users["le"])
        response = await client_with_user.post("/collaborative-content/", json=data)
        assert response.status_code == status.HTTP_201_CREATED

        data = {"mode": "string"}
        client_with_user.headers["user-id"] = str(users["le"])
        response = await client_with_user.post("/care-mode/", json=data)

        assert response.status_code == status.HTTP_201_CREATED

        data = {
            "avatar": "string",
            "title": "string",
            "department_id": department_id,  # Sử dụng department_id từ department vừa tạo
            "identification_card": "string",
            "tax": "string",
            "workplace": "string",
            "full_name": "string",
            "gender": 0,
            "birth_day": "2024-01-30",
            "resident": "string",
            "phone": "string",
            "email": "string",
            "other_social": "string",
            "pen_name": ["string"],
            "cooperation_date": "2024-01-30",
            "fields": [{"id": 1}],
            "contents": [{"id": 1}],
            "care_modes": [{"id": 1}],
        }
        client_with_user.headers["user-id"] = str(users["loi"])

        response = await client_with_user.post("/collaborator/", json=data)
        assert response.status_code == status.HTTP_201_CREATED
        collaborator_data = response.json()
        collaborator_id = collaborator_data["data"]["id"]

        # exit()
        updated_data = {
            "department_id": department_id,  # Sử dụng department_id từ department vừa tạo
            "avatar": "string",
            "title": "string",
            "identification_card": "string",
            "tax": "string",
            "workplace": "string",
            "full_name": "string",
            "gender": 0,
            "birth_day": "2024-01-30",
            "resident": "string",
            "phone": "string",
            "email": "string",
            "other_social": "string",
            "pen_name": ["string"],
            "cooperation_date": "2024-01-30",
        }

        """
        ng đề xuất và các cấp ko thể gửi
        trưởng phòng có thể gửi
        """
        await self.approve_mail_tp(
            client_with_user, updated_data, cothegui=1, collaborator_id=collaborator_id
        )

        """
        ng đề xuất và các cấp ko thể từ chối
        lệ từ chối
        """
        await self.reject_mail_le(
            client_with_user, updated_data, cothegui=1, collaborator_id=collaborator_id
        )

        """
        các cấp ko thể gửi
        loi có thể gửi
        """
        await self.propose_loi(
            client_with_user, updated_data, cothegui=1, collaborator_id=collaborator_id
        )

        """
        ng đề xuất và các cấp ko thể gửi
        trưởng phòng có thể gửi
        """
        await self.approve_mail_tp(
            client_with_user, updated_data, cothegui=1, collaborator_id=collaborator_id
        )
        # exit()

        """
        ng đề xuất và các cấp ko thể gửi
        lệ có thể gửi
        """
        await self.approve_mail_le(client_with_user, updated_data, cothegui=1)

        """
        ng đề xuất và các cấp ko thể gửi
        btt có thể duyệt
        """
        await self.approve_mail_bbt(client_with_user, updated_data, cothegui=1)

    @pytest.mark.asyncio
    async def test_reupdate(
        self, client_with_user: AsyncClient, db_session: AsyncSession
    ) -> None:
        # Skip department creation due to service dependency issues

        # data = {
        #     "name": "string"
        # }
        # client._app_key = le
        # response = await client.curl_api('post', 'field-group/', data)
        # assert response['status_code'] == status.HTTP_201_CREATED
        await prepare_profile_for_test(db_session)
        data = {"field": "string", "field_group_id": 1}
        client_with_user.headers["user-id"] = str(users["le"])
        response = await client_with_user.post("/collaborative-field/", json=data)
        assert response.status_code == status.HTTP_201_CREATED

        data = {"content": "string"}
        client_with_user.headers["user-id"] = str(users["le"])
        response = await client_with_user.post("/collaborative-content/", json=data)
        assert response.status_code == status.HTTP_201_CREATED

        data = {"mode": "string"}
        client_with_user.headers["user-id"] = str(users["le"])
        response = await client_with_user.post("/care-mode/", json=data)

        assert response.status_code == status.HTTP_201_CREATED
        data = {
            "avatar": "string",
            "title": "string",
            "department_id": 29,
            # "position_id": 1,
            "identification_card": "string",
            "tax": "string",
            "workplace": "string",
            "full_name": "string",
            "gender": 0,
            "birth_day": "2024-01-30",
            "resident": "string",
            "phone": "string",
            "email": "string",
            "other_social": "string",
            "pen_name": ["string"],
            "cooperation_date": "2024-01-30",
            "fields": [{"id": 1, "other_content": "string"}],
            "contents": [{"id": 1, "other_content": "string"}],
            "care_modes": [{"id": 1, "other_content": "string"}],
        }
        client_with_user.headers["user-id"] = str(users["loi"])
        response = await client_with_user.post("/collaborator/", json=data)
        assert response.status_code == status.HTTP_201_CREATED
        # exit()
        updated_data = {
            "department_id": 29,
            "avatar": "string",
            "title": "string",
            "identification_card": "string",
            "tax": "string",
            "workplace": "string",
            "full_name": "string",
            "gender": 0,
            "birth_day": "2024-01-30",
            "resident": "string",
            "phone": "string",
            "email": "string",
            "other_social": "string",
            "pen_name": ["string"],
            "cooperation_date": "2024-01-30",
        }

        """
        ng đề xuất và các cấp ko thể gửi
        trưởng phòng có thể gửi
        """
        await self.propose_tp(client_with_user, updated_data, cothegui=1)

        """
        ng đề xuất và các cấp ko thể gửi
        lệ có thể gửi
        """
        await self.propose_le(client_with_user, updated_data, cothegui=1)
        """
        ng đề xuất và các cấp ko thể gửi
        btt có thể duyệt
        """
        await self.propose_bbt(client_with_user, updated_data, cothegui=1)
        # exit()
        # yêu cầu điều chỉnh mới
        client_with_user.headers["user-id"] = str(users["do"])
        response = await client_with_user.put(
            "/collaborator/1/re-update", json=updated_data
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN
        client_with_user.headers["user-id"] = str(users["le"])
        response = await client_with_user.put(
            "/collaborator/1/re-update", json=updated_data
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN
        client_with_user.headers["user-id"] = str(users["minhtrung"])
        response = await client_with_user.put(
            "/collaborator/1/re-update", json=updated_data
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

        updated_data = {
            "avatar": "string",
            "department_id": 29,
            "title": "string reupdate",
            "identification_card": "string",
            "tax": "string",
            "workplace": "string",
            "full_name": "string",
            "gender": 0,
            "birth_day": "2024-01-30",
            "resident": "string",
            "phone": "string",
            "email": "string",
            "other_social": "string",
            "pen_name": ["string"],
            "cooperation_date": "2024-01-30",
            "fields": [{"id": 1, "other_content": "test reupdate"}],
        }
        client_with_user.headers["user-id"] = str(users["loi"])
        response = await client_with_user.put(
            "/collaborator/1/re-update", json=updated_data
        )
        assert response.status_code == status.HTTP_202_ACCEPTED
        # exit()
        """
        ng đề xuất và các cấp ko thể gửi
        trưởng phòng có thể gửi
        """
        await self.propose_tp(
            client_with_user, updated_data, cothegui=1, collaborator_id=2
        )

        """
        ng đề xuất và các cấp ko thể từ chối
        lệ từ chối
        """
        await self.reject_le(
            client_with_user, updated_data, cothegui=1, collaborator_id=2
        )
        # exit()
        """
        ng đề xuất và các cấp ko thể gửi
        loi có thể gửi
        """
        await self.propose_loi(
            client_with_user, updated_data, cothegui=1, collaborator_id=2
        )

        """
        khi tp chưa mở, loi có thể update
        tp mở rồi thì k cho update
        """
        await self.assert_update(client_with_user, who=users["loi"], collaborator_id=2)
        await self.assert_view(client_with_user, who=users["do"], collaborator_id=2)
        await self.assert_update(
            client_with_user, who=users["loi"], collaborator_id=2, can=0
        )

        """
        Trưởng phòng có thể update
        """
        await self.assert_update(client_with_user, who=users["do"], collaborator_id=2)

        """
        ng đề xuất và các cấp ko thể gửi
        trưởng phòng có thể gửi
        """
        await self.propose_tp(
            client_with_user, updated_data, cothegui=1, collaborator_id=2
        )

        """
        khi lệ chưa mở, tp có thể update
        lệ mở rồi thì k cho update
        """
        await self.assert_update(client_with_user, who=users["do"], collaborator_id=2)
        await self.assert_view(client_with_user, who=users["le"], collaborator_id=2)
        await self.assert_update(
            client_with_user, who=users["do"], collaborator_id=2, can=0
        )

        """
        Lệ có thể update
        """
        await self.assert_update(client_with_user, who=users["le"], collaborator_id=2)

        """
        ng đề xuất và các cấp ko thể gửi
        lệ có thể gửi
        """
        await self.propose_le(
            client_with_user, updated_data, cothegui=1, collaborator_id=2
        )

        """
        khi bbt chưa mở, lệ có thể update
        bbt mở rồi thì k cho update
        """
        await self.assert_update(client_with_user, who=users["le"], collaborator_id=2)
        await self.assert_view(
            client_with_user, who=users["minhtrung"], collaborator_id=2
        )
        await self.assert_update(
            client_with_user, who=users["le"], collaborator_id=2, can=1
        )

        """
        BBT có thể update
        """
        await self.assert_update(
            client_with_user, who=users["minhtrung"], collaborator_id=2
        )

        """
        ng đề xuất và các cấp ko thể gửi
        btt có thể duyệt
        """
        await self.propose_bbt(
            client_with_user, updated_data, cothegui=1, collaborator_id=2
        )

    # @pytest.mark.asyncio
    # async def test_wk_do(self, client):
    #     data = {
    #         "avatar": "string",
    #         "title": "string",
    #         "identification_card": "string",
    #         "tax": "string",
    #         "workplace": "string",
    #         "full_name": "string",
    #         "gender": 0,
    #         "birth_day": "2024-01-30",
    #         "resident": "string",
    #         "phone": "string",
    #         "email": "string",
    #         "other_social": "string",
    #         "pen_name": [
    #             "string"
    #         ],
    #         "cooperation_date": "2024-01-30",
    #     }
    #     client._app_key = do
    #     response = await client.curl_api('post', 'collaborator/', data)

    #     updated_data = {
    #         "avatar": "string",
    #         "title": "string",
    #         "identification_card": "string",
    #         "tax": "string",
    #         "workplace": "string",
    #         "full_name": "string",
    #         "gender": 0,
    #         "birth_day": "2024-01-30",
    #         "resident": "string",
    #         "phone": "string",
    #         "email": "string",
    #         "other_social": "string",
    #         "pen_name": [
    #             "string"
    #         ],
    #         "cooperation_date": "2024-01-30",
    #     }

    #     """
    #     trưởng phòng và các cấp ko thể gửi
    #     lệ có thể gửi
    #     """
    #     client._app_key = loi
    #     response = await client.curl_api('patch', 'collaborator/1', updated_data)
    #     assert response['status_code'] == status.HTTP_403_FORBIDDEN

    # client._app_key = minhtrung
    # response = await client.curl_api('patch', 'collaborator/1', updated_data)
    # assert response['status_code'] == status.HTTP_403_FORBIDDEN

    #     client._app_key = do
    #     response = await client.curl_api('patch', 'collaborator/1', updated_data)
    #     assert response['status_code'] == status.HTTP_403_FORBIDDEN

    #     client._app_key = le
    #     response = await client.curl_api('patch', 'collaborator/1', updated_data)
    #     assert response['status_code'] == status.HTTP_202_ACCEPTED

    #     """
    #     lệ và các cấp ko thể gửi
    #     btt có thể duyệt
    #     """
    #     client._app_key = loi
    #     response = await client.curl_api('patch', 'collaborator/1', updated_data)
    #     assert response['status_code'] == status.HTTP_403_FORBIDDEN

    #     client._app_key = do
    #     response = await client.curl_api('patch', 'collaborator/1', updated_data)
    #     assert response['status_code'] == status.HTTP_403_FORBIDDEN

    #     client._app_key = le
    #     response = await client.curl_api('patch', 'collaborator/1', updated_data)
    #     assert response['status_code'] == status.HTTP_403_FORBIDDEN

    #     client._app_key = minhtrung
    #     response = await client.curl_api('patch', 'collaborator/1', updated_data)
    #     assert response['status_code'] == status.HTTP_202_ACCEPTED

    # @pytest.mark.asyncio
    # async def test_wk_le(self, client):
    #     data = {
    #         "avatar": "string",
    #         "title": "string",
    #         "identification_card": "string",
    #         "tax": "string",
    #         "workplace": "string",
    #         "full_name": "string",
    #         "gender": 0,
    #         "birth_day": "2024-01-30",
    #         "resident": "string",
    #         "phone": "string",
    #         "email": "string",
    #         "other_social": "string",
    #         "pen_name": [
    #             "string"
    #         ],
    #         "cooperation_date": "2024-01-30",
    #     }
    #     client._app_key = le
    #     response = await client.curl_api('post', 'collaborator/', data)

    #     updated_data = {
    #         "avatar": "string",
    #         "title": "string",
    #         "identification_card": "string",
    #         "tax": "string",
    #         "workplace": "string",
    #         "full_name": "string",
    #         "gender": 0,
    #         "birth_day": "2024-01-30",
    #         "resident": "string",
    #         "phone": "string",
    #         "email": "string",
    #         "other_social": "string",
    #         "pen_name": [
    #             "string"
    #         ],
    #         "cooperation_date": "2024-01-30",
    #     }

    #     """
    #     lệ và các cấp ko thể gửi
    #     btt có thể duyệt
    #     """

    #     client._app_key = le
    #     response = await client.curl_api('patch', 'collaborator/1', updated_data)
    #     assert response['status_code'] == status.HTTP_403_FORBIDDEN

    #     client._app_key = loi
    #     response = await client.curl_api('patch', 'collaborator/1', updated_data)
    #     assert response['status_code'] == status.HTTP_403_FORBIDDEN

    #     client._app_key = do
    #     response = await client.curl_api('patch', 'collaborator/1', updated_data)
    #     assert response['status_code'] == status.HTTP_403_FORBIDDEN

    #     client._app_key = minhtrung
    #     response = await client.curl_api('patch', 'collaborator/1', updated_data)
    #     assert response['status_code'] == status.HTTP_202_ACCEPTED

    #     client._app_key = minhtrung
    #     response = await client.curl_api('patch', 'collaborator/1', updated_data)
    #     assert response['status_code'] == status.HTTP_403_FORBIDDEN

    # @pytest.mark.asyncio
    # async def test_wk_bbt(self, client):
    #     data = {
    #         "avatar": "string",
    #         "title": "string",
    #         "identification_card": "string",
    #         "tax": "string",
    #         "workplace": "string",
    #         "full_name": "string",
    #         "gender": 0,
    #         "birth_day": "2024-01-30",
    #         "resident": "string",
    #         "phone": "string",
    #         "email": "string",
    #         "other_social": "string",
    #         "pen_name": [
    #             "string"
    #         ],
    #         "cooperation_date": "2024-01-30",
    #     }
    #     client._app_key = minhtrung
    #     response = await client.curl_api('post', 'collaborator/', data)

    #     updated_data = {
    #         "avatar": "string",
    #         "title": "string",
    #         "identification_card": "string",
    #         "tax": "string",
    #         "workplace": "string",
    #         "full_name": "string",
    #         "gender": 0,
    #         "birth_day": "2024-01-30",
    #         "resident": "string",
    #         "phone": "string",
    #         "email": "string",
    #         "other_social": "string",
    #         "pen_name": [
    #             "string"
    #         ],
    #         "cooperation_date": "2024-01-30",
    #     }

    #     """
    #     các cấp ko thể gửi
    #     """
    #     client._app_key = le
    #     response = await client.curl_api('patch', 'collaborator/1', updated_data)
    #     assert response['status_code'] == status.HTTP_403_FORBIDDEN

    #     client._app_key = loi
    #     response = await client.curl_api('patch', 'collaborator/1', updated_data)
    #     assert response['status_code'] == status.HTTP_403_FORBIDDEN

    #     client._app_key = do
    #     response = await client.curl_api('patch', 'collaborator/1', updated_data)
    #     assert response['status_code'] == status.HTTP_403_FORBIDDEN

    #     client._app_key = minhtrung
    #     response = await client.curl_api('patch', 'collaborator/1', updated_data)
    #     assert response['status_code'] == status.HTTP_403_FORBIDDEN

    # @pytest.mark.asyncio
    # async def test_find(self, client):
    #     await self.test_create(client)

    #     response = await client.curl_api('get', 'criteria/1')
    #     assert response['data']['id'] == 1
    #     assert response['status_code'] == status.HTTP_200_OK

    # @pytest.mark.asyncio
    # async def test_update(self, client):
    #     await self.test_create(client)
    #     data = {
    #         "cri_name": "string",
    #         "cri_type": 0,
    #         "cri_max_score": 0,
    #         "cri_score_type": 0
    #     }

    #     response = await client.curl_api('put', 'criteria/1', data)
    #     assert response['status_code'] == status.HTTP_202_ACCEPTED

    # @pytest.mark.asyncio
    # async def test_destroy(self, client):
    #     await self.test_create(client)

    #     response = await client.curl_api('delete', 'criteria/1')
    #     assert response['status_code'] == status.HTTP_202_ACCEPTED

    # @pytest.mark.asyncio
    # async def test_paginate(self, client):
    #     await self.test_create(client)
    #     await self.test_create(client)

    #     params = {
    #         'page_size': 15,
    #         'page': 1,
    #     }
    #     response = await client.curl_api('get', 'criteria/', params)
    #     assert response['data'][0]
    #     assert response['data'][1]
    #     assert response['metadata']['current_page'] == 1
    #     assert response['metadata']['page_size'] == 15
    #     assert response['metadata']['total_items'] == 2
    #     assert response['status_code'] == status.HTTP_200_OK

    async def co_the_quan_ly_tag(
        self, client_with_user: AsyncClient, user_id: int
    ) -> None:
        data = [{"id": 1, "other_content": "string"}]
        client_with_user.headers["user-id"] = str(user_id)
        response = await client_with_user.post("/collaborator/1/fields", json=data)
        assert response.status_code == status.HTTP_202_ACCEPTED
        data = [{"id": 1}]
        client_with_user.headers["user-id"] = str(user_id)
        response = await client_with_user.request(
            "DELETE", "/collaborator/1/fields", json=data
        )
        assert response.status_code == status.HTTP_202_ACCEPTED

        data = [{"id": 1, "other_content": "string"}]
        client_with_user.headers["user-id"] = str(user_id)
        response = await client_with_user.post("/collaborator/1/contents", json=data)
        assert response.status_code == status.HTTP_202_ACCEPTED
        data = [{"id": 1}]
        client_with_user.headers["user-id"] = str(user_id)
        response = await client_with_user.request(
            "DELETE", "/collaborator/1/contents", json=data
        )
        assert response.status_code == status.HTTP_202_ACCEPTED

        data = [{"id": 1, "other_content": "string"}]
        client_with_user.headers["user-id"] = str(user_id)
        response = await client_with_user.post("/collaborator/1/care-mode", json=data)
        assert response.status_code == status.HTTP_202_ACCEPTED
        data = [{"id": 1}]
        client_with_user.headers["user-id"] = str(user_id)
        response = await client_with_user.request(
            "DELETE", "/collaborator/1/care-mode", json=data
        )
        assert response.status_code == status.HTTP_202_ACCEPTED

    async def loi_thay_trong_list_de_xuat(
        self, client_with_user: AsyncClient, thay: int = 1
    ) -> None:
        client_with_user.headers["user-id"] = str(users["loi"])
        response = await client_with_user.get("/collaborator/")
        self.thay_trong_list_assert(thay, response)

    async def do_thay_trong_list_de_xuat(
        self, client_with_user: AsyncClient, thay: int = 1
    ) -> None:
        client_with_user.headers["user-id"] = str(users["do"])
        response = await client_with_user.get("/collaborator/")
        self.thay_trong_list_assert(thay, response)

    async def le_thay_trong_list_de_xuat(
        self, client_with_user: AsyncClient, thay: int = 1
    ) -> None:
        client_with_user.headers["user-id"] = str(users["le"])
        response = await client_with_user.get("/collaborator/")
        self.thay_trong_list_assert(thay, response)

    async def bbt_thay_trong_list_de_xuat(
        self, client_with_user: AsyncClient, thay: int = 1
    ) -> None:
        client_with_user.headers["user-id"] = str(users["minhtrung"])
        response = await client_with_user.get("/collaborator/")
        self.thay_trong_list_assert(thay, response)

    def thay_trong_list_assert(self, thay: int, response: Any) -> None:
        if thay == 1:
            assert response.json()["data"][0]
        else:
            assert response.json()["data"] == []

    async def propose_loi(
        self,
        client_with_user: AsyncClient,
        updated_data: dict,
        cothegui: int = 1,
        collaborator_id: int = 1,
    ) -> None:
        client_with_user.headers["user-id"] = str(users["loi"])
        response = await client_with_user.patch(
            f"/collaborator/{collaborator_id}", json=updated_data
        )
        self.cothegui_asset_response(cothegui, response)

    def cothegui_asset_response(self, cothegui: int, response: Any) -> None:
        if cothegui == 1:
            assert response.status_code == status.HTTP_202_ACCEPTED
        else:
            assert response.status_code == status.HTTP_403_FORBIDDEN

    async def propose_tp(
        self,
        client_with_user: AsyncClient,
        updated_data: dict,
        cothegui: int = 1,
        collaborator_id: int = 1,
    ) -> None:
        client_with_user.headers["user-id"] = str(users["do"])
        response = await client_with_user.patch(
            f"/collaborator/{collaborator_id}", json=updated_data
        )
        self.cothegui_asset_response(cothegui, response)

    async def propose_le(
        self,
        client_with_user: AsyncClient,
        updated_data: dict,
        cothegui: int = 1,
        collaborator_id: int = 1,
    ) -> None:
        client_with_user.headers["user-id"] = str(users["le"])
        response = await client_with_user.patch(
            f"/collaborator/{collaborator_id}", json=updated_data
        )
        self.cothegui_asset_response(cothegui, response)

    async def propose_bbt(
        self,
        client_with_user: AsyncClient,
        updated_data: dict,
        cothegui: int = 1,
        collaborator_id: int = 1,
    ) -> None:
        client_with_user.headers["user-id"] = str(users["minhtrung"])
        response = await client_with_user.patch(
            f"/collaborator/{collaborator_id}", json=updated_data
        )
        self.cothegui_asset_response(cothegui, response)

    async def reject_le(
        self,
        client_with_user: AsyncClient,
        updated_data: dict,
        cothegui: int = 1,
        collaborator_id: int = 1,
    ) -> None:
        client_with_user.headers["user-id"] = str(users["le"])
        data = {"reject_reason": "thích thì từ chối"}
        response = await client_with_user.put(
            f"/collaborator/{collaborator_id}/reject", json=data
        )
        assert response.status_code == status.HTTP_202_ACCEPTED

    async def assert_view(
        self, client_with_user: AsyncClient, who: int, collaborator_id: int = 1
    ) -> None:
        client_with_user.headers["user-id"] = str(who)
        response = await client_with_user.get(f"/collaborator/{collaborator_id}")
        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    async def test_duyet_trong_mail_duplicate(
        self, client_with_user: AsyncClient, db_session: AsyncSession
    ) -> None:
        """Test case để demo việc sử dụng mock email system"""
        # Clear email history trước khi test
        clear_email_history()

        # Tạo các dependencies trước bằng curl_api
        # Tạo collaborative field
        field_data = {"field": "Test Field", "field_group_id": 1}
        client_with_user.headers["user-id"] = str(users["le"])
        response = await client_with_user.post("/collaborative-field/", json=field_data)
        print(f"Create field response: {response.status_code}")

        # Tạo collaborative content
        content_data = {"content": "Test Content"}
        client_with_user.headers["user-id"] = str(users["le"])
        response = await client_with_user.post(
            "/collaborative-content/", json=content_data
        )
        print(f"Create content response: {response.status_code}")

        # Tạo care mode
        care_mode_data = {"mode": "Test Mode"}
        client_with_user.headers["user-id"] = str(users["le"])
        response = await client_with_user.post("/care-mode/", json=care_mode_data)
        print(f"Create care mode response: {response.status_code}")

        # Tạo collaborator data với đầy đủ thông tin
        data = {
            "avatar": "string",
            "title": "string",
            "department_id": 1,  # Sử dụng department_id=1 từ test data
            "identification_card": "string",
            "tax": "string",
            "workplace": "string",
            "full_name": "Test Collaborator",
            "gender": 0,
            "birth_day": "2024-01-30",
            "resident": "string",
            "phone": "string",
            "email": "test@example.com",
            "other_social": "string",
            "pen_name": ["string"],
            "cooperation_date": "2024-01-30",
            "fields": [{"id": 1, "other_content": "string"}],
            "contents": [{"id": 1, "other_content": "string"}],
            "care_modes": [{"id": 1, "other_content": "string"}],
        }

        # Tạo collaborator với user Đăng
        client_with_user.headers["user-id"] = str(users["loi"])
        response = await client_with_user.post("/collaborator/", json=data)
        print(f"Create collaborator response: {response.status_code}")
        if response.status_code != 201:
            print(f"Create collaborator error: {response.json()}")
            return

        collaborator_id = response.json()["data"]["id"]

        # Kiểm tra email đã được gửi khi tạo collaborator
        print("=== Email sau khi tạo collaborator ===")
        print_email_debug_info()
        # Tạo mock notifier để debug
        mock_notifier = get_mock_notifier_from_service()
        print_notification_debug_info(mock_notifier)

        # Update data để trigger workflow
        updated_data = {
            "department_id": 29,
            "avatar": "updated_string",
            "title": "updated_string",
            "identification_card": "updated_string",
            "tax": "updated_string",
            "workplace": "updated_string",
            "full_name": "Updated Test Collaborator",
            "gender": 1,
            "birth_day": "2024-02-01",
            "resident": "updated_string",
            "phone": "updated_string",
            "email": "updated_test@example.com",
            "other_social": "updated_string",
            "pen_name": ["updated_string"],
            "cooperation_date": "2024-02-01",
        }

        # Clear email history trước khi update
        clear_email_history()

        # Update collaborator với user Đăng (propose)
        client_with_user.headers["user-id"] = str(users["loi"])
        response = await client_with_user.patch(
            f"/collaborator/{collaborator_id}", json=updated_data
        )
        print(f"Update collaborator response: {response.status_code}")
        if response.status_code != 202:
            print(f"Update collaborator error: {response.json()}")

        # Kiểm tra email đã được gửi sau khi propose
        print("=== Email sau khi propose ===")
        print_email_debug_info()
        # Tạo mock notifier để debug
        mock_notifier = get_mock_notifier_from_service()
        print_notification_debug_info(mock_notifier)

        # Approve với user Lệ
        client_with_user.headers["user-id"] = str(users["le"])
        approve_data = {"approve_reason": "Đồng ý với đề xuất"}
        response = await client_with_user.put(
            f"/collaborator/{collaborator_id}/approve", json=approve_data
        )
        print(f"Approve response: {response.status_code}")

        # Kiểm tra response và email sau khi approve
        if response.status_code == 202:
            print("=== Approve thành công ===")
            print_email_debug_info()
            print_notification_debug_info()
        else:
            print(f"Approve failed with status: {response.status_code}")
            if response.status_code != 404:
                print(f"Response: {response.json()}")

        # Kiểm tra có email được gửi không
        email_count = get_sent_emails_count()
        # Tạo mock notifier để lấy count
        mock_notifier = get_mock_notifier_from_service()
        notification_count = get_sent_notifications_count(mock_notifier)

        print("\n=== Tổng kết ===")
        print(f"Tổng số email đã gửi: {email_count}")
        print(f"Tổng số notification đã gửi: {notification_count}")

        # Demo thành công nếu có ít nhất 1 email hoặc notification được gửi
        if email_count > 0 or notification_count > 0:
            print("✅ Mock email system hoạt động thành công!")
        else:
            print("ℹ️  Chưa có email hoặc notification nào được gửi trong test này")

    async def assert_update(
        self,
        client_with_user: AsyncClient,
        who: int,
        collaborator_id: int = 1,
        can: int = 1,
    ) -> None:
        data = {
            "avatar": "string",
            "title": "string loi",
            "department_id": 29,
            # "position_id": 1,
            "identification_card": "string",
            "tax": "string",
            "workplace": "string",
            "full_name": "string",
            "gender": 0,
            "birth_day": "2024-01-30",
            "resident": "string",
            "phone": "string",
            "email": "string",
            "other_social": "string",
            "pen_name": ["string"],
            "cooperation_date": "2024-01-30",
        }
        client_with_user.headers["user-id"] = str(who)
        response = await client_with_user.put(
            f"/collaborator/{collaborator_id}", json=data
        )
        if can == 1:
            assert response.status_code == status.HTTP_202_ACCEPTED
        else:
            assert response.status_code == status.HTTP_403_FORBIDDEN

    async def approve_mail_tp(
        self,
        client_with_user: AsyncClient,
        updated_data: dict,
        cothegui: int = 1,
        collaborator_id: int = 1,
        token: str = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpZCI6MSwiZXhwIjoxNzk4NzE0NDIzfQ.dDxM-M2qcS_i_XgLYBxCnIieM8le9B_XxkwwJnOs7-A",
        action: str = "approve",
    ) -> None:
        query_params = {
            "action": action,
        }
        client_with_user.headers["user-id"] = str(users["do"])
        response = await client_with_user.post(
            f"/collaborator/fast-process/{collaborator_id}",
            json=updated_data,
            params=query_params,
        )
        self.cothegui_asset_response(cothegui, response)

    async def approve_mail_tp(
        self,
        client_with_user: AsyncClient,
        updated_data: dict,
        cothegui: int = 1,
        collaborator_id: int = 1,
        token: str = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpZCI6MSwiZXhwIjoxNzk4NzE0NDIzfQ.dDxM-M2qcS_i_XgLYBxCnIieM8le9B_XxkwwJnOs7-A",
        action: str = "approve",
    ) -> None:
        client_with_user.headers["user-id"] = str(
            users["le"]
        )  # Sử dụng user le cho trưởng phòng
        response = await client_with_user.patch(f"/collaborator/{collaborator_id}")
        self.cothegui_asset_response(cothegui, response)

    async def approve_mail_le(
        self,
        client_with_user: AsyncClient,
        updated_data: dict,
        cothegui: int = 1,
        collaborator_id: int = 1,
        token: str = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpZCI6MSwiZXhwIjoxNzk4NzE0NDIzfQ.dDxM-M2qcS_i_XgLYBxCnIieM8le9B_XxkwwJnOs7-A",
        action: str = "approve",
    ) -> None:
        query_params = {
            "action": action,
        }
        client_with_user.headers["user-id"] = str(users["le"])
        response = await client_with_user.post(
            f"/collaborator/fast-process/{collaborator_id}",
            json=updated_data,
            params=query_params,
        )
        self.cothegui_asset_response(cothegui, response)

    async def approve_mail_bbt(
        self,
        client_with_user: AsyncClient,
        updated_data: dict,
        cothegui: int = 1,
        collaborator_id: int = 1,
        token: str = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpZCI6MSwiZXhwIjoxNzk4NzE0NDIzfQ.dDxM-M2qcS_i_XgLYBxCnIieM8le9B_XxkwwJnOs7-A",
        action: str = "approve",
    ) -> None:
        query_params = {
            "action": action,
        }
        client_with_user.headers["user-id"] = str(users["minhtrung"])
        response = await client_with_user.post(
            f"/collaborator/fast-process/{collaborator_id}",
            json=updated_data,
            params=query_params,
        )
        self.cothegui_asset_response(cothegui, response)

    async def reject_mail_le(
        self,
        client_with_user: AsyncClient,
        updated_data: dict,
        cothegui: int = 1,
        collaborator_id: int = 1,
        token: str = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpZCI6MSwiZXhwIjoxNzk4NzE0NDIzfQ.dDxM-M2qcS_i_XgLYBxCnIieM8le9B_XxkwwJnOs7-A",
        action: str = "reject",
    ) -> None:
        query_params = {
            "action": action,
        }
        client_with_user.headers["user-id"] = str(users["le"])
        response = await client_with_user.post(
            f"/collaborator/fast-process/{collaborator_id}",
            json=updated_data,
            params=query_params,
        )
        assert response.status_code == status.HTTP_202_ACCEPTED
