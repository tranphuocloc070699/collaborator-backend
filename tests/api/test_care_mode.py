import sys
from pathlib import Path

path_root = Path(__file__).parents[2]
sys.path.append(str(path_root))

import pytest
from fastapi import status
from sqlalchemy import delete

from app.modules.care_mode.domain.models import CareMode


class TestCareMode:
    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "data",
        [
            {"mode": "test"},
            {"mode": "test", "index": 1},
        ],
    )
    async def test_create(self, client, data):
        response = await client.post("care-mode/", json=data)
        body = response.json()
        data_id = body["data"]["id"]
        assert response.status_code == status.HTTP_201_CREATED
        assert data_id > 0  # ID should be positive

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "should_find, expected_status",
        [
            (True, status.HTTP_200_OK),
            (False, status.HTTP_404_NOT_FOUND),
        ],
    )
    async def test_find(self, client, should_find, expected_status):
        data = {"mode": "test", "index": 0}

        # Tạo một document
        response = await client.post("care-mode/", json=data)
        body = response.json()
        data_id = body["data"]["id"]

        # Kiểm tra tìm kiếm
        target_id = data_id if should_find else 999999
        response = await client.get(f"care-mode/{target_id}")
        body = response.json()

        assert response.status_code == expected_status
        if should_find:
            assert body["data"]["id"] == data_id

    @pytest.mark.asyncio
    async def test_paginate(self, client, db_session):
        # Xóa toàn bộ dữ liệu cũ
        await db_session.execute(delete(CareMode))
        await db_session.commit()

        data = {"mode": "test", "index": 0}
        response = await client.post("care-mode/", json=data)
        body = response.json()
        data_id = body["data"]["id"]

        params = {"page_size": 10, "page": 1, "order": "asc", "sort_by": "id"}
        response = await client.get("care-mode/", params=params)
        body = response.json()

        assert body["data"][0]["id"] == data_id
        assert body["metadata"]["current_page"] == 1
        assert body["metadata"]["page_size"] == 10
        assert body["metadata"]["total_items"] >= 1
        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    async def test_update(self, client):
        data = {"mode": "test", "index": 0}
        response = await client.post("care-mode/", json=data)
        body = response.json()
        data_id = body["data"]["id"]

        update_data = {"mode": "test update"}
        response = await client.put(f"care-mode/{data_id}", json=update_data)
        body = response.json()

        assert response.status_code == status.HTTP_202_ACCEPTED
        assert body["data"]["mode"] == "test update"

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "should_delete, expected_status",
        [
            (True, status.HTTP_202_ACCEPTED),
            (False, status.HTTP_404_NOT_FOUND),
        ],
    )
    async def test_destroy(self, client, should_delete, expected_status):
        data = {"mode": "test", "index": 0}

        if should_delete:
            response = await client.post("care-mode/", json=data)
            body = response.json()
            data_id = body["data"]["id"]
        else:
            data_id = 999999

        response = await client.delete(f"care-mode/{data_id}")
        body = response.json()

        assert response.status_code == expected_status
        if should_delete:
            assert body["data"]["id"] == data_id
