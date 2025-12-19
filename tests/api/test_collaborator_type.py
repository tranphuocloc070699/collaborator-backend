import pytest
from fastapi import status
from httpx import AsyncClient


@pytest.mark.asyncio
class TestCollaboratorType:
    async def test_create(self, client: AsyncClient):
        data = {"type": "test"}
        response = await client.post("/collaborator-types/", json=data)
        assert response.status_code == status.HTTP_201_CREATED
        body = response.json()["data"]
        assert body["type"] == data["type"]
        assert "id" in body

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "should_find, expected_status",
        [
            (True, status.HTTP_200_OK),
            (False, status.HTTP_404_NOT_FOUND),
        ],
    )
    async def test_find(self, client: AsyncClient, should_find, expected_status):
        # Tạo document thật để test trường hợp tìm thấy
        create_data = {"type": "find_test"}
        create_response = await client.post("/collaborator-types/", json=create_data)
        new_id = create_response.json()["data"]["id"]

        target_id = new_id if should_find else 999999
        response = await client.get(f"/collaborator-types/{target_id}")
        assert response.status_code == expected_status
        if should_find:
            body = response.json()["data"]
            assert body["id"] == new_id
            assert body["type"] == create_data["type"]

    @pytest.mark.asyncio
    async def test_paginate(self, client: AsyncClient):
        for i in range(3):
            await client.post(
                "/collaborator-types/", json={"type": f"paginate_test_{i}"}
            )

        params = {"page_size": 2, "page": 1}
        response = await client.get("/collaborator-types/", params=params)
        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        assert len(body["data"]) == 2
        assert body["metadata"]["current_page"] == 1
        assert body["metadata"]["page_size"] == 2
        assert body["metadata"]["total_items"] >= 3

    @pytest.mark.asyncio
    async def test_update(self, client: AsyncClient):
        create_response = await client.post(
            "/collaborator-types/", json={"type": "to_update"}
        )
        item_id = create_response.json()["data"]["id"]

        update_data = {"type": "updated_type"}
        response = await client.put(f"/collaborator-types/{item_id}", json=update_data)
        assert response.status_code == status.HTTP_202_ACCEPTED
        body = response.json()["data"]
        assert body["type"] == update_data["type"]
        assert body["id"] == item_id

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "should_delete, expected_status",
        [
            (True, status.HTTP_202_ACCEPTED),
            (False, status.HTTP_404_NOT_FOUND),
        ],
    )
    async def test_destroy(self, client: AsyncClient, should_delete, expected_status):
        if should_delete:
            create_response = await client.post(
                "/collaborator-types/", json={"type": "to_delete"}
            )
            item_id = create_response.json()["data"]["id"]
        else:
            item_id = 999999

        response = await client.delete(f"/collaborator-types/{item_id}")
        assert response.status_code == expected_status
        if should_delete:
            body = response.json()["data"]
            assert body["id"] == item_id
            # Verify đã bị xoá
            get_response = await client.get(f"/collaborator-types/{item_id}")
            assert get_response.status_code == status.HTTP_404_NOT_FOUND
