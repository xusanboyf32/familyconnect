# backend/tests/test_specialists.py

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
@pytest.mark.specialists
async def test_get_all_specialists(client: AsyncClient):
    response = await client.get("/api/v1/specialists/")
    assert response.status_code == 200
    result = response.json()
    assert "items" in result
    assert isinstance(result["items"], list)
    assert "total" in result
    assert isinstance(result["total"], int)


@pytest.mark.asyncio
@pytest.mark.specialists
async def test_get_specialists_by_type_psychologist(client: AsyncClient):
    response = await client.get("/api/v1/specialists/type/psychologist")
    assert response.status_code == 200
    result = response.json()
    assert "items" in result


@pytest.mark.asyncio
@pytest.mark.specialists
async def test_get_specialists_by_type_imam(client: AsyncClient):
    response = await client.get("/api/v1/specialists/type/imam")
    assert response.status_code == 200


@pytest.mark.asyncio
@pytest.mark.specialists
async def test_get_specialists_by_type_lawyer(client: AsyncClient):
    response = await client.get("/api/v1/specialists/type/lawyer")
    assert response.status_code == 200


@pytest.mark.asyncio
@pytest.mark.specialists
async def test_get_specialists_invalid_type(client: AsyncClient):
    response = await client.get("/api/v1/specialists/type/invalid")
    assert response.status_code == 422


@pytest.mark.asyncio
@pytest.mark.specialists
async def test_get_specialist_not_found(client: AsyncClient):
    response = await client.get(
        "/api/v1/specialists/00000000-0000-0000-0000-000000000000"
    )
    assert response.status_code == 404


@pytest.mark.asyncio
@pytest.mark.specialists
async def test_get_specialists_pagination(client: AsyncClient):
    response = await client.get("/api/v1/specialists/?page=1&limit=5")
    assert response.status_code == 200
    result = response.json()
    assert len(result["items"]) <= 5


@pytest.mark.asyncio
@pytest.mark.specialists
async def test_get_specialists_invalid_limit(client: AsyncClient):
    response = await client.get("/api/v1/specialists/?limit=100")
    assert response.status_code == 422


@pytest.mark.asyncio
@pytest.mark.specialists
async def test_get_my_profile_unauthorized(client: AsyncClient):
    response = await client.get("/api/v1/specialists/me")
    assert response.status_code == 403


@pytest.mark.asyncio
@pytest.mark.specialists
async def test_get_my_profile_as_user(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.get(
        "/api/v1/specialists/me",
        headers=auth_headers,
    )
    assert response.status_code == 403
