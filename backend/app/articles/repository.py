# backend/app/articles/repository.py

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.articles.enums import ArticleStatus
from app.articles.models import Article
from app.articles.schemas import ArticleCreateRequest, ArticleUpdateRequest
from app.core.logging import logger


# ─────────────────────────────────────────
# GET
# ─────────────────────────────────────────

async def get_by_id(
    article_id: uuid.UUID,
    db: AsyncSession,
) -> Article | None:
    result = await db.execute(
        select(Article).where(Article.id == article_id)
    )
    return result.scalar_one_or_none()


async def get_published(
    db: AsyncSession,
) -> list[Article]:
    result = await db.execute(
        select(Article).where(
            Article.status == ArticleStatus.PUBLISHED,
        ).order_by(Article.created_at.desc())
    )
    return list(result.scalars().all())


async def get_by_specialist(
    specialist_id: uuid.UUID,
    db: AsyncSession,
) -> list[Article]:
    result = await db.execute(
        select(Article).where(
            Article.specialist_id == specialist_id,
        ).order_by(Article.created_at.desc())
    )
    return list(result.scalars().all())


async def get_my_articles(
    specialist_id: uuid.UUID,
    db: AsyncSession,
) -> list[Article]:
    result = await db.execute(
        select(Article).where(
            Article.specialist_id == specialist_id,
        ).order_by(Article.created_at.desc())
    )
    return list(result.scalars().all())


# ─────────────────────────────────────────
# CREATE
# ─────────────────────────────────────────

async def create(
    specialist_id: uuid.UUID,
    data: ArticleCreateRequest,
    db: AsyncSession,
) -> Article:
    article = Article(
        specialist_id=specialist_id,
        title_uz=data.title_uz,
        content_uz=data.content_uz,
        title_ru=data.title_ru,
        content_ru=data.content_ru,
        title_en=data.title_en,
        content_en=data.content_en,
        image_url=data.image_url,
    )
    article.slug = article.generate_slug(data.title_uz)
    db.add(article)
    await db.flush()
    logger.info(
        f"Article yaratildi: "
        f"id={article.id} "
        f"specialist_id={specialist_id}"
    )
    return article


# ─────────────────────────────────────────
# UPDATE
# ─────────────────────────────────────────

async def update(
    article: Article,
    data: ArticleUpdateRequest,
    db: AsyncSession,
) -> Article:
    update_data = data.model_dump(exclude_none=True)

    if not update_data:
        return article

    for field, value in update_data.items():
        setattr(article, field, value)

    await db.flush()
    logger.info(f"Article yangilandi: id={article.id}")
    return article


# ─────────────────────────────────────────
# DELETE
# ─────────────────────────────────────────

async def delete(
    article: Article,
    db: AsyncSession,
) -> None:
    await db.delete(article)
    await db.flush()
    logger.info(f"Article o'chirildi: id={article.id}")
