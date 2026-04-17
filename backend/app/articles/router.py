# backend/app/articles/router.py

from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.articles import service
from app.articles.schemas import (
    ArticleCreateRequest,
    ArticleListResponse,
    ArticleResponse,
    ArticleUpdateRequest,
)
from app.core.database import get_db
from app.core.deps import CurrentSpecialist, CurrentUser

router = APIRouter(
    prefix="/articles",
    tags=["Articles"],
)


# ─────────────────────────────────────────
# LOGIN KERAK — userlar o'qiydi
# ─────────────────────────────────────────

@router.get(
    "/",
    response_model=ArticleListResponse,
    status_code=200,
    summary="Barcha maqolalar",
)
async def get_published_articles(
    current_user: CurrentUser,
    lang: str = Query(default="uz", pattern="^(uz|ru|en)$"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
) -> ArticleListResponse:
    return await service.get_published_articles(
        db=db,
        lang=lang,
        page=page,
        limit=limit,
    )


@router.get(
    "/specialist/{specialist_id}",
    response_model=ArticleListResponse,
    status_code=200,
    summary="Mutaxassis maqolalari",
)
async def get_specialist_articles(
    specialist_id: UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> ArticleListResponse:
    return await service.get_specialist_articles(
        specialist_id=specialist_id,
        db=db,
    )


@router.get(
    "/{article_id}",
    response_model=ArticleResponse,
    status_code=200,
    summary="Bitta maqola",
)
async def get_article(
    article_id: UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> ArticleResponse:
    return await service.get_article(
        article_id=article_id,
        db=db,
    )


# ─────────────────────────────────────────
# SPECIALIST — maqola boshqarish
# ─────────────────────────────────────────

@router.get(
    "/my",
    response_model=ArticleListResponse,
    status_code=200,
    summary="O'z maqolalari",
)
async def get_my_articles(
    current_specialist: CurrentSpecialist,
    db: AsyncSession = Depends(get_db),
) -> ArticleListResponse:
    return await service.get_my_articles(
        current_specialist=current_specialist,
        db=db,
    )


@router.post(
    "/",
    response_model=ArticleResponse,
    status_code=201,
    summary="Maqola yaratish",
)
async def create_article(
    data: ArticleCreateRequest,
    current_specialist: CurrentSpecialist,
    db: AsyncSession = Depends(get_db),
) -> ArticleResponse:
    return await service.create_article(
        current_specialist=current_specialist,
        data=data,
        db=db,
    )


@router.patch(
    "/{article_id}",
    response_model=ArticleResponse,
    status_code=200,
    summary="Maqola tahrirlash",
)
async def update_article(
    article_id: UUID,
    data: ArticleUpdateRequest,
    current_specialist: CurrentSpecialist,
    db: AsyncSession = Depends(get_db),
) -> ArticleResponse:
    return await service.update_article(
        article_id=article_id,
        current_specialist=current_specialist,
        data=data,
        db=db,
    )


@router.post(
    "/{article_id}/publish",
    response_model=ArticleResponse,
    status_code=200,
    summary="Maqolani publish qilish",
)
async def publish_article(
    article_id: UUID,
    current_specialist: CurrentSpecialist,
    db: AsyncSession = Depends(get_db),
) -> ArticleResponse:
    return await service.publish_article(
        article_id=article_id,
        current_specialist=current_specialist,
        db=db,
    )


@router.post(
    "/{article_id}/unpublish",
    response_model=ArticleResponse,
    status_code=200,
    summary="Maqolani unpublish qilish",
)
async def unpublish_article(
    article_id: UUID,
    current_specialist: CurrentSpecialist,
    db: AsyncSession = Depends(get_db),
) -> ArticleResponse:
    return await service.unpublish_article(
        article_id=article_id,
        current_specialist=current_specialist,
        db=db,
    )


@router.delete(
    "/{article_id}",
    status_code=200,
    summary="Maqolani o'chirish",
)
async def delete_article(
    article_id: UUID,
    current_specialist: CurrentSpecialist,
    db: AsyncSession = Depends(get_db),
) -> dict:
    return await service.delete_article(
        article_id=article_id,
        current_specialist=current_specialist,
        db=db,
    )
