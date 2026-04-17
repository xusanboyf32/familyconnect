# backend/tests/test_users.py

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
@pytest.mark.users
async def test_get_profile_success(
    client: AsyncClient,
    auth_headers: dict,
    registered_user: dict,
):
    response = await client.get(
        "/api/v1/users/me",
        headers=auth_headers,
    )
    assert response.status_code == 200
    result = response.json()

    # Strong assertions
    assert "id" in result
    assert isinstance(result["id"], str)
    assert "first_name" in result
    assert isinstance(result["first_name"], str)
    assert "email" in result
    assert result["email"] == registered_user["email"]
    assert "is_active" in result
    assert result["is_active"] is True

    # Xavfsizlik — password ko'rinmasin
    assert "password_hash" not in result
    assert "password" not in result
    assert "is_deleted" not in result


@pytest.mark.asyncio
@pytest.mark.users
async def test_get_profile_unauthorized(client: AsyncClient):
    response = await client.get("/api/v1/users/me")
    assert response.status_code == 403


@pytest.mark.asyncio
@pytest.mark.users
async def test_get_profile_invalid_token(
    client: AsyncClient,
    invalid_token_headers: dict,
):
    response = await client.get(
        "/api/v1/users/me",
        headers=invalid_token_headers,
    )
    assert response.status_code == 401


@pytest.mark.asyncio
@pytest.mark.users
async def test_get_profile_expired_token(
    client: AsyncClient,
    expired_token_headers: dict,
):
    response = await client.get(
        "/api/v1/users/me",
        headers=expired_token_headers,
    )
    assert response.status_code == 401


@pytest.mark.asyncio
@pytest.mark.users
async def test_update_profile_success(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.patch(
        "/api/v1/users/me",
        headers=auth_headers,
        json={"first_name": "Yangi"},
    )
    assert response.status_code == 200
    result = response.json()
    assert result["first_name"] == "Yangi"


@pytest.mark.asyncio
@pytest.mark.users
async def test_update_profile_short_name(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.patch(
        "/api/v1/users/me",
        headers=auth_headers,
        json={"first_name": "A"},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
@pytest.mark.users
async def test_update_profile_empty_body(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.patch(
        "/api/v1/users/me",
        headers=auth_headers,
        json={},
    )
    assert response.status_code == 400


@pytest.mark.asyncio
@pytest.mark.users
async def test_change_password_success(
    client: AsyncClient,
    auth_headers: dict,
    registered_user: dict,
):
    response = await client.patch(
        "/api/v1/users/me/password",
        headers=auth_headers,
        json={
            "old_password": registered_user["password"],
            "new_password": "NewPass123!@#$",
        },
    )
    assert response.status_code == 200
    assert response.json()["message"] == "Parol muvaffaqiyatli o'zgartirildi"


@pytest.mark.asyncio
@pytest.mark.users
async def test_change_password_wrong_old(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.patch(
        "/api/v1/users/me/password",
        headers=auth_headers,
        json={
            "old_password": "WrongPass123!@#",
            "new_password": "NewPass123!@#$",
        },
    )
    assert response.status_code == 400


@pytest.mark.asyncio
@pytest.mark.users
async def test_change_password_same_as_old(
    client: AsyncClient,
    auth_headers: dict,
    registered_user: dict,
):
    response = await client.patch(
        "/api/v1/users/me/password",
        headers=auth_headers,
        json={
            "old_password": registered_user["password"],
            "new_password": registered_user["password"],
        },
    )
    assert response.status_code == 400
