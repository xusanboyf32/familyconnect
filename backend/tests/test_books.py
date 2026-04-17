# backend/tests/test_books.py

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
@pytest.mark.books
async def test_get_books_unauthorized(client: AsyncClient):
    response = await client.get("/api/v1/books/")
    assert response.status_code == 403


@pytest.mark.asyncio
@pytest.mark.books
async def test_get_books_authorized(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.get(
        "/api/v1/books/",
        headers=auth_headers,
    )
    assert response.status_code == 200
    result = response.json()
    assert "items" in result
    assert isinstance(result["items"], list)
    assert "total" in result


@pytest.mark.asyncio
@pytest.mark.books
async def test_get_books_by_category_psychology(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.get(
        "/api/v1/books/category/psychology",
        headers=auth_headers,
    )
    assert response.status_code == 200


@pytest.mark.asyncio
@pytest.mark.books
async def test_get_books_by_category_religion(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.get(
        "/api/v1/books/category/religion",
        headers=auth_headers,
    )
    assert response.status_code == 200


@pytest.mark.asyncio
@pytest.mark.books
async def test_get_books_invalid_category(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.get(
        "/api/v1/books/category/invalid",
        headers=auth_headers,
    )
    assert response.status_code == 422


@pytest.mark.asyncio
@pytest.mark.books
async def test_get_book_not_found(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.get(
        "/api/v1/books/00000000-0000-0000-0000-000000000000",
        headers=auth_headers,
    )
    assert response.status_code == 404


@pytest.mark.asyncio
@pytest.mark.books
async def test_create_book_as_user(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.post(
        "/api/v1/books/",
        headers=auth_headers,
        json={
            "title_uz": "Test kitob",
            "author": "Test muallif",
            "file_url": "https://example.com/book.pdf",
            "category": "family",
        },
    )
    assert response.status_code == 403


@pytest.mark.asyncio
@pytest.mark.books
async def test_get_books_pagination(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.get(
        "/api/v1/books/?page=1&limit=5",
        headers=auth_headers,
    )
    assert response.status_code == 200
    result = response.json()
    assert len(result["items"]) <= 5
