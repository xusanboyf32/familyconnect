# backend/tests/test_bookings.py

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
@pytest.mark.bookings
async def test_create_booking_unauthorized(client: AsyncClient):
    response = await client.post("/api/v1/bookings/")
    assert response.status_code == 403


@pytest.mark.asyncio
@pytest.mark.bookings
async def test_create_booking_specialist_not_found(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.post(
        "/api/v1/bookings/",
        headers=auth_headers,
        json={
            "specialist_id": "00000000-0000-0000-0000-000000000000",
            "first_name": "Sardor",
            "last_name": "Toshmatov",
            "phone": "+998901234567",
            "purpose": "Oilaviy maslahat kerak",
        },
    )
    assert response.status_code == 404


@pytest.mark.asyncio
@pytest.mark.bookings
async def test_create_booking_invalid_phone(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.post(
        "/api/v1/bookings/",
        headers=auth_headers,
        json={
            "specialist_id": "00000000-0000-0000-0000-000000000000",
            "first_name": "Sardor",
            "last_name": "Toshmatov",
            "phone": "998901234567",
            "purpose": "Oilaviy maslahat kerak",
        },
    )
    assert response.status_code == 422


@pytest.mark.asyncio
@pytest.mark.bookings
async def test_create_booking_short_purpose(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.post(
        "/api/v1/bookings/",
        headers=auth_headers,
        json={
            "specialist_id": "00000000-0000-0000-0000-000000000000",
            "first_name": "Sardor",
            "last_name": "Toshmatov",
            "phone": "+998901234567",
            "purpose": "qisqa",
        },
    )
    assert response.status_code == 422


@pytest.mark.asyncio
@pytest.mark.bookings
async def test_get_my_bookings_unauthorized(client: AsyncClient):
    response = await client.get("/api/v1/bookings/my")
    assert response.status_code == 403


@pytest.mark.asyncio
@pytest.mark.bookings
async def test_get_my_bookings_authorized(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.get(
        "/api/v1/bookings/my",
        headers=auth_headers,
    )
    assert response.status_code == 200
    result = response.json()
    assert "items" in result
    assert isinstance(result["items"], list)
    assert "total" in result
    assert isinstance(result["total"], int)


@pytest.mark.asyncio
@pytest.mark.bookings
async def test_get_booking_not_found(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.get(
        "/api/v1/bookings/00000000-0000-0000-0000-000000000000",
        headers=auth_headers,
    )
    assert response.status_code == 404


@pytest.mark.asyncio
@pytest.mark.bookings
async def test_cancel_booking_not_found(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.patch(
        "/api/v1/bookings/00000000-0000-0000-0000-000000000000/cancel",
        headers=auth_headers,
    )
    assert response.status_code == 404
