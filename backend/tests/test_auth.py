# backend/tests/test_auth.py

import pytest
from httpx import AsyncClient

from tests.conftest import make_user_data


# ─────────────────────────────────────────
# REGISTER
# ─────────────────────────────────────────

@pytest.mark.asyncio
@pytest.mark.auth
async def test_register_success(client: AsyncClient):
    data = make_user_data()
    response = await client.post("/api/v1/auth/register", json=data)

    assert response.status_code == 201
    result = response.json()

    # Strong assertions
    assert "tokens" in result
    assert isinstance(result["tokens"]["access_token"], str)
    assert len(result["tokens"]["access_token"]) > 10
    assert isinstance(result["tokens"]["refresh_token"], str)
    assert result["tokens"]["token_type"] == "bearer"
    assert "suggested_password" in result
    assert isinstance(result["suggested_password"], str)
    assert len(result["suggested_password"]) >= 12


@pytest.mark.asyncio
@pytest.mark.auth
async def test_register_weak_password(client: AsyncClient):
    data = make_user_data()
    data["password"] = "weak"
    response = await client.post("/api/v1/auth/register", json=data)
    assert response.status_code == 422


@pytest.mark.asyncio
@pytest.mark.auth
async def test_register_short_password(client: AsyncClient):
    data = make_user_data()
    data["password"] = "Short1!"
    response = await client.post("/api/v1/auth/register", json=data)
    assert response.status_code == 422


@pytest.mark.asyncio
@pytest.mark.auth
async def test_register_no_uppercase(client: AsyncClient):
    data = make_user_data()
    data["password"] = "testpass123!@#"
    response = await client.post("/api/v1/auth/register", json=data)
    assert response.status_code == 422


@pytest.mark.asyncio
@pytest.mark.auth
async def test_register_no_special_char(client: AsyncClient):
    data = make_user_data()
    data["password"] = "TestPass12345"
    response = await client.post("/api/v1/auth/register", json=data)
    assert response.status_code == 422


@pytest.mark.asyncio
@pytest.mark.auth
async def test_register_invalid_phone(client: AsyncClient):
    data = make_user_data()
    data["phone"] = "998901234567"
    response = await client.post("/api/v1/auth/register", json=data)
    assert response.status_code == 422


@pytest.mark.asyncio
@pytest.mark.auth
async def test_register_invalid_email(client: AsyncClient):
    data = make_user_data()
    data["email"] = "notanemail"
    response = await client.post("/api/v1/auth/register", json=data)
    assert response.status_code == 422


@pytest.mark.asyncio
@pytest.mark.auth
async def test_register_duplicate_phone(client: AsyncClient):
    data = make_user_data()
    await client.post("/api/v1/auth/register", json=data)

    data["email"] = f"new_{data['email']}"
    response = await client.post("/api/v1/auth/register", json=data)
    assert response.status_code == 409


@pytest.mark.asyncio
@pytest.mark.auth
async def test_register_duplicate_email(client: AsyncClient):
    data = make_user_data()
    await client.post("/api/v1/auth/register", json=data)

    data["phone"] = "+998" + str(__import__("random").randint(900000000, 999999999))
    response = await client.post("/api/v1/auth/register", json=data)
    assert response.status_code == 409


@pytest.mark.asyncio
@pytest.mark.auth
async def test_register_short_name(client: AsyncClient):
    data = make_user_data()
    data["first_name"] = "A"
    response = await client.post("/api/v1/auth/register", json=data)
    assert response.status_code == 422


# ─────────────────────────────────────────
# LOGIN
# ─────────────────────────────────────────

@pytest.mark.asyncio
@pytest.mark.auth
async def test_login_success(client: AsyncClient, registered_user: dict):
    response = await client.post(
        "/api/v1/auth/login",
        json={
            "phone": registered_user["phone"],
            "password": registered_user["password"],
        },
    )
    assert response.status_code == 200
    result = response.json()
    assert isinstance(result["access_token"], str)
    assert len(result["access_token"]) > 10
    assert isinstance(result["refresh_token"], str)
    assert result["token_type"] == "bearer"


@pytest.mark.asyncio
@pytest.mark.auth
async def test_login_wrong_password(client: AsyncClient, registered_user: dict):
    response = await client.post(
        "/api/v1/auth/login",
        json={
            "phone": registered_user["phone"],
            "password": "WrongPass123!@#",
        },
    )
    assert response.status_code == 401


@pytest.mark.asyncio
@pytest.mark.auth
async def test_login_wrong_phone(client: AsyncClient):
    response = await client.post(
        "/api/v1/auth/login",
        json={
            "phone": "+998909999991",
            "password": "TestPass123!@#",
        },
    )
    assert response.status_code == 401


@pytest.mark.asyncio
@pytest.mark.auth
async def test_login_invalid_phone_format(client: AsyncClient):
    response = await client.post(
        "/api/v1/auth/login",
        json={
            "phone": "998901234567",
            "password": "TestPass123!@#",
        },
    )
    assert response.status_code == 422


# ─────────────────────────────────────────
# REFRESH TOKEN
# ─────────────────────────────────────────

@pytest.mark.asyncio
@pytest.mark.auth
async def test_refresh_token_success(
    client: AsyncClient,
    registered_user: dict,
):
    response = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": registered_user["refresh_token"]},
    )
    assert response.status_code == 200
    result = response.json()
    assert isinstance(result["access_token"], str)
    assert len(result["access_token"]) > 10


@pytest.mark.asyncio
@pytest.mark.auth
async def test_refresh_token_invalid(client: AsyncClient):
    response = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": "invalid.token.here"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
@pytest.mark.auth
async def test_refresh_with_access_token(
    client: AsyncClient,
    registered_user: dict,
):
    # Access token ni refresh o'rnida ishlatish → 401
    response = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": registered_user["access_token"]},
    )
    assert response.status_code == 401
