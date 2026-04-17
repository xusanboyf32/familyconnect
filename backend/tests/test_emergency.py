# backend/tests/test_emergency.py

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
@pytest.mark.health
async def test_health_check(client: AsyncClient):
    response = await client.get("/health")
    assert response.status_code == 200
    result = response.json()
    assert result["status"] == "ok"
    assert isinstance(result["app"], str)
    assert result["app"] == "FamilyConnect"
    assert result["env"] == "development"


@pytest.mark.asyncio
@pytest.mark.health
async def test_docs_available(client: AsyncClient):
    response = await client.get("/docs")
    assert response.status_code == 200


@pytest.mark.asyncio
@pytest.mark.health
async def test_openapi_json(client: AsyncClient):
    response = await client.get("/openapi.json")
    assert response.status_code == 200
    result = response.json()
    assert "openapi" in result
    assert "paths" in result
