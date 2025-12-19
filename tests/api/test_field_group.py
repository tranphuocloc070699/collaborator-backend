import pytest
from fastapi import status

BASE_URL = "field-group/"

class TestFieldGroup:

    async def _create_field_group(self, client, name="test"):
        response = await client.post(BASE_URL, json={"name": name})
        assert response.status_code == status.HTTP_201_CREATED
        response_data = response.json()
        return response_data["data"]["id"]

    @pytest.mark.asyncio
    async def test_create(self, client):
        data_id = await self._create_field_group(client)
        assert data_id > 0

    @pytest.mark.asyncio
    async def test_find(self, client):
        data_id = await self._create_field_group(client)
        # Find existing
        response = await client.get(f"{BASE_URL}{data_id}")
        assert response.status_code == status.HTTP_200_OK
        response_data = response.json()
        assert response_data["data"]["id"] == data_id
        # Find non-existing
        response = await client.get(f"{BASE_URL}999999")
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_paginate(self, client):
        data_id = await self._create_field_group(client)
        params = {"page_size": 10, "page": 1, "order": "asc"}
        response = await client.get(BASE_URL, params=params)
        assert response.status_code == status.HTTP_200_OK
        response_data = response.json()
        assert response_data["data"][0]["id"] == data_id
        assert response_data["metadata"]["current_page"] == 1
        assert response_data["metadata"]["page_size"] == 10
        assert response_data["metadata"]["total_items"] >= 1

    @pytest.mark.asyncio
    async def test_update(self, client):
        data_id = await self._create_field_group(client)
        update_data = {"name": "test update"}
        response = await client.put(f"{BASE_URL}{data_id}", json=update_data)
        assert response.status_code == status.HTTP_202_ACCEPTED
        response_data = response.json()
        assert response_data["data"]["name"] == "test update"

    @pytest.mark.asyncio
    async def test_destroy(self, client):
        data_id = await self._create_field_group(client)
        # Delete existing
        response = await client.delete(f"{BASE_URL}{data_id}")
        assert response.status_code == status.HTTP_202_ACCEPTED
        response_data = response.json()
        assert response_data["data"]["id"] == data_id
        # Delete non-existing
        response = await client.delete(f"{BASE_URL}999999")
        assert response.status_code == status.HTTP_404_NOT_FOUND
