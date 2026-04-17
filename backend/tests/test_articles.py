# backend/tests/test_articles.py

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
@pytest.mark.articles
async def test_get_articles_unauthorized(client: AsyncClient):
    response = await client.get("/api/v1/articles/")
    assert response.status_code == 403


@pytest.mark.asyncio
@pytest.mark.articles
async def test_get_articles_authorized(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.get(
        "/api/v1/articles/",
        headers=auth_headers,
    )
    assert response.status_code == 200
    result = response.json()
    assert "items" in result
    assert isinstance(result["items"], list)
    assert "total" in result
    assert isinstance(result["total"], int)


@pytest.mark.asyncio
@pytest.mark.articles
async def test_get_articles_lang_uz(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.get(
        "/api/v1/articles/?lang=uz",
        headers=auth_headers,
    )
    assert response.status_code == 200


@pytest.mark.asyncio
@pytest.mark.articles
async def test_get_articles_lang_ru(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.get(
        "/api/v1/articles/?lang=ru",
        headers=auth_headers,
    )
    assert response.status_code == 200


@pytest.mark.asyncio
@pytest.mark.articles
async def test_get_articles_lang_en(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.get(
        "/api/v1/articles/?lang=en",
        headers=auth_headers,
    )
    assert response.status_code == 200


@pytest.mark.asyncio
@pytest.mark.articles
async def test_get_articles_invalid_lang(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.get(
        "/api/v1/articles/?lang=de",
        headers=auth_headers,
    )
    assert response.status_code == 422


@pytest.mark.asyncio
@pytest.mark.articles
async def test_get_article_not_found(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.get(
        "/api/v1/articles/00000000-0000-0000-0000-000000000000",
        headers=auth_headers,
    )
    assert response.status_code == 404


@pytest.mark.asyncio
@pytest.mark.articles
async def test_create_article_as_user(
    client: AsyncClient,
    auth_headers: dict,
):
    response = await client.post(
        "/api/v1/articles/",
        headers=auth_headers,
        json={
            "title_uz": "Test maqola",
            "content_uz": "Test kontent " * 5,
        },
    )
    assert response.status_code == 403


@pytest.mark.asyncio
@pytest.mark.articles
async def test_create_article_unauthorized(client: AsyncClient):
    response = await client.post("/api/v1/articles/")
    assert response.status_code == 403
