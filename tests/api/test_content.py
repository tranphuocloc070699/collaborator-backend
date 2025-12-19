import sys
from pathlib import Path

path_root = Path(__file__).parents[2]
sys.path.append(str(path_root))

import pytest
from fastapi import status
from sqlalchemy import delete

from app.modules.content.domain.models import CollaborativeContent


class TestContent:
    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "data",
        [
            {"content": "test"},
        ],
    )
    async def test_create(self, client, data):
        response = await client.post("collaborative-content/", json=data)
        assert response.status_code == status.HTTP_201_CREATED
        data_id = response.json()["data"]["id"]
        assert data_id > 0  # ID chỉ cần > 0

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "should_find, expected_status",
        [
            (True, status.HTTP_200_OK),
            (False, status.HTTP_404_NOT_FOUND),
        ],
    )
    async def test_find(self, client, should_find, expected_status):
        create_data = {"content": "test"}
        create_response = await client.post("collaborative-content/", json=create_data)
        new_id = create_response.json()["data"]["id"]

        target_id = new_id if should_find else 999999
        response = await client.get(f"collaborative-content/{target_id}")
        assert response.status_code == expected_status

        if should_find:
            body = response.json()["data"]
            assert body["id"] == new_id
            assert body["content"] == create_data["content"]

    @pytest.mark.asyncio
    async def test_paginate(self, client, db_session):
        # Cleanup old data
        await db_session.execute(delete(CollaborativeContent))
        await db_session.commit()

        create_data = {"content": "test"}
        create_response = await client.post("collaborative-content/", json=create_data)
        new_id = create_response.json()["data"]["id"]

        params = {"page_size": 10, "page": 1, "order": "asc", "sort_by": "id"}
        response = await client.get("collaborative-content/", params=params)
        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        assert body["data"][0]["id"] == new_id
        assert body["metadata"]["current_page"] == 1
        assert body["metadata"]["page_size"] == 10
        assert body["metadata"]["total_items"] >= 1

    @pytest.mark.asyncio
    async def test_update(self, client):
        create_response = await client.post(
            "collaborative-content/", json={"content": "test"}
        )
        new_id = create_response.json()["data"]["id"]

        update_data = {"content": "test update"}
        response = await client.put(f"collaborative-content/{new_id}", json=update_data)
        assert response.status_code == status.HTTP_202_ACCEPTED
        body = response.json()["data"]
        assert body["content"] == "test update"
        assert body["id"] == new_id

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "should_delete, expected_status",
        [
            (True, status.HTTP_202_ACCEPTED),
            (False, status.HTTP_404_NOT_FOUND),
        ],
    )
    async def test_destroy(self, client, should_delete, expected_status):
        if should_delete:
            create_response = await client.post(
                "collaborative-content/", json={"content": "test"}
            )
            new_id = create_response.json()["data"]["id"]
        else:
            new_id = 999999

        response = await client.delete(f"collaborative-content/{new_id}")
        assert response.status_code == expected_status

        if should_delete:
            body = response.json()["data"]
            assert body["id"] == new_id
            # Verify nó đã bị xoá
            get_response = await client.get(f"collaborative-content/{new_id}")
            assert get_response.status_code == status.HTTP_404_NOT_FOUND
