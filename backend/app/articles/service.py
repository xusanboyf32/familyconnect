# backend/app/articles/service.py

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.articles import repository as article_repo
from app.articles.enums import ArticleStatus
from app.articles.schemas import (
    ArticleCreateRequest,
    ArticleListResponse,
    ArticleResponse,
    ArticleUpdateRequest,
)
from app.core.exceptions import BadRequestError, ForbiddenError, NotFoundError
from app.core.logging import logger
from app.specialists.models import Specialist


# ─────────────────────────────────────────
# BARCHA PUBLISHED (login kerak)
# ─────────────────────────────────────────

async def get_published_articles(
    db: AsyncSession,
    lang: str = "uz",
    page: int = 1,
    limit: int = 10,
) -> ArticleListResponse:
    articles = await article_repo.get_published(db)

    start = (page - 1) * limit
    end   = start + limit
    paginated = articles[start:end]

    logger.info(
        f"Articles olindi: "
        f"total={len(articles)} "
        f"lang={lang} "
        f"page={page}"
    )

    return ArticleListResponse(
        items=[ArticleResponse.model_validate(a) for a in paginated],
        total=len(articles),
    )


# ─────────────────────────────────────────
# SPECIALIST MAQOLALARI (ochiq)
# ─────────────────────────────────────────

async def get_specialist_articles(
    specialist_id: uuid.UUID,
    db: AsyncSession,
) -> ArticleListResponse:
    articles = await article_repo.get_by_specialist(specialist_id, db)

    published = [
        a for a in articles
        if a.status == ArticleStatus.PUBLISHED
    ]

    return ArticleListResponse(
        items=[ArticleResponse.model_validate(a) for a in published],
        total=len(published),
    )


# ─────────────────────────────────────────
# BITTA MAQOLA
# ─────────────────────────────────────────

async def get_article(
    article_id: uuid.UUID,
    db: AsyncSession,
) -> ArticleResponse:
    article = await article_repo.get_by_id(article_id, db)
    if not article:
        raise NotFoundError("Maqola topilmadi")
    if article.status != ArticleStatus.PUBLISHED:
        raise NotFoundError("Maqola topilmadi")
    return ArticleResponse.model_validate(article)


# ─────────────────────────────────────────
# O'Z MAQOLALARI
# ─────────────────────────────────────────

async def get_my_articles(
    current_specialist: Specialist,
    db: AsyncSession,
) -> ArticleListResponse:
    articles = await article_repo.get_my_articles(
        current_specialist.id, db
    )
    return ArticleListResponse(
        items=[ArticleResponse.model_validate(a) for a in articles],
        total=len(articles),
    )


# ─────────────────────────────────────────
# MAQOLA YARATISH
# ─────────────────────────────────────────

async def create_article(
    current_specialist: Specialist,
    data: ArticleCreateRequest,
    db: AsyncSession,
) -> ArticleResponse:
    article = await article_repo.create(
        specialist_id=current_specialist.id,
        data=data,
        db=db,
    )
    logger.info(
        f"Article yaratildi: "
        f"id={article.id} "
        f"specialist={current_specialist.id}"
    )
    return ArticleResponse.model_validate(article)


# ─────────────────────────────────────────
# MAQOLA TAHRIRLASH
# ─────────────────────────────────────────

async def update_article(
    article_id: uuid.UUID,
    current_specialist: Specialist,
    data: ArticleUpdateRequest,
    db: AsyncSession,
) -> ArticleResponse:
    article = await article_repo.get_by_id(article_id, db)
    if not article:
        raise NotFoundError("Maqola topilmadi")

    # Faqat o'z maqolasini tahrirlaydi
    if article.specialist_id != current_specialist.id:
        raise ForbiddenError("Bu maqolani tahrirlash huquqi yo'q")

    if not data.model_dump(exclude_none=True):
        raise BadRequestError("O'zgartirish uchun ma'lumot yuboring")

    updated = await article_repo.update(article, data, db)
    return ArticleResponse.model_validate(updated)


# ─────────────────────────────────────────
# PUBLISH / UNPUBLISH
# ─────────────────────────────────────────

async def publish_article(
    article_id: uuid.UUID,
    current_specialist: Specialist,
    db: AsyncSession,
) -> ArticleResponse:
    article = await article_repo.get_by_id(article_id, db)
    if not article:
        raise NotFoundError("Maqola topilmadi")

    if article.specialist_id != current_specialist.id:
        raise ForbiddenError("Bu maqolani publish qilish huquqi yo'q")

    if article.status == ArticleStatus.PUBLISHED:
        raise BadRequestError("Maqola allaqachon published")

    article.publish()
    await db.flush()

    logger.info(f"Article published: id={article_id}")
    return ArticleResponse.model_validate(article)


async def unpublish_article(
    article_id: uuid.UUID,
    current_specialist: Specialist,
    db: AsyncSession,
) -> ArticleResponse:
    article = await article_repo.get_by_id(article_id, db)
    if not article:
        raise NotFoundError("Maqola topilmadi")

    if article.specialist_id != current_specialist.id:
        raise ForbiddenError("Bu maqolani unpublish qilish huquqi yo'q")

    if article.status == ArticleStatus.DRAFT:
        raise BadRequestError("Maqola allaqachon draft")

    article.unpublish()
    await db.flush()

    logger.info(f"Article unpublished: id={article_id}")
    return ArticleResponse.model_validate(article)


# ─────────────────────────────────────────
# O'CHIRISH
# ─────────────────────────────────────────

async def delete_article(
    article_id: uuid.UUID,
    current_specialist: Specialist,
    db: AsyncSession,
) -> dict:
    article = await article_repo.get_by_id(article_id, db)
    if not article:
        raise NotFoundError("Maqola topilmadi")

    if article.specialist_id != current_specialist.id:
        raise ForbiddenError("Bu maqolani o'chirish huquqi yo'q")

    await article_repo.delete(article, db)

    logger.info(f"Article o'chirildi: id={article_id}")
    return {"message": "Maqola muvaffaqiyatli o'chirildi"}
