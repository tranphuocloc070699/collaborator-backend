# tests/api/test_simple.py
import pytest
from fastapi import status


class TestSimple:
    @pytest.mark.asyncio
    async def test_root(self, client):
        response = await client.get("/health")
        assert response.status_code == status.HTTP_200_OK
