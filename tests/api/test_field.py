# tests/api/test_field.py
import pytest
from fastapi import status


class TestField:
    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "data",
        [
            {"field": "test"},
            {"field": "test", "star": "string"},
        ],
    )
    async def test_create(self, client, data):
        response = await client.post("collaborative-field/", json=data)
        payload = response.json()
        data_id = payload["data"]["id"]

        assert response.status_code == status.HTTP_201_CREATED
        # Best Practice: Không bao giờ assert một ID cụ thể.
        # Chỉ cần kiểm tra nó là một số nguyên dương là đủ.
        assert isinstance(data_id, int)
        assert data_id > 0

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "id_offset, expected_status, check_data_id",
        [
            (0, status.HTTP_200_OK, True),  # 0 nghĩa là dùng chính ID vừa tạo
            (9999, status.HTTP_404_NOT_FOUND, False),  # một ID không tồn tại
        ],
    )
    async def test_find(self, client, id_offset, expected_status, check_data_id):
        data = {"field": "test_for_find", "star": "string"}
        response = await client.post("collaborative-field/", json=data)
        created_id = response.json()["data"]["id"]

        # Best Practice: Làm cho test linh hoạt.
        # Nếu id_offset là 0, dùng ID vừa tạo. Nếu khác, dùng ID giả.
        target_id = created_id + id_offset if id_offset != 0 else created_id

        response = await client.get(f"collaborative-field/{target_id}")

        assert response.status_code == expected_status

        if check_data_id:
            payload = response.json()
            assert payload["data"]["id"] == created_id

    @pytest.mark.asyncio
    async def test_paginate(self, client):
        data = {"field": "test_for_paginate", "star": "string"}
        response = await client.post("collaborative-field/", json=data)
        created_id = response.json()["data"]["id"]

        params = {"page_size": 10, "page": 1, "order": "desc", "sort_by": "id"}
        response = await client.get("collaborative-field/", params=params)
        payload = response.json()

        assert response.status_code == status.HTTP_200_OK
        assert payload["metadata"]["total_items"] >= 1
        # Kiểm tra xem ID vừa tạo có nằm trong danh sách trả về không
        found_item = any(item["id"] == created_id for item in payload["data"])
        assert found_item is True

    @pytest.mark.asyncio
    async def test_update(self, client):
        data = {"field": "test_to_update", "star": "string"}
        response = await client.post("collaborative-field/", json=data)
        created_id = response.json()["data"]["id"]

        update_data = {"field": "test updated"}
        response = await client.put(
            f"collaborative-field/{created_id}", json=update_data
        )
        payload = response.json()

        assert response.status_code == status.HTTP_202_ACCEPTED
        assert payload["data"]["field"] == "test updated"

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "id_offset, expected_status, check_data_id",
        [
            (0, status.HTTP_202_ACCEPTED, True),
            (9999, status.HTTP_404_NOT_FOUND, False),
        ],
    )
    async def test_destroy(self, client, id_offset, expected_status, check_data_id):
        data = {"field": "test_to_destroy", "star": "string"}
        response = await client.post("collaborative-field/", json=data)
        created_id = response.json()["data"]["id"]

        target_id = created_id + id_offset if id_offset != 0 else created_id

        response = await client.delete(f"collaborative-field/{target_id}")

        assert response.status_code == expected_status

        if check_data_id:
            payload = response.json()
            assert payload["data"]["id"] == created_id