# backend/app/books/service.py

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.books import repository as book_repo
from app.books.enums import BookCategory
from app.books.schemas import (
    BookCreateRequest,
    BookListResponse,
    BookResponse,
    BookUpdateRequest,
)
from app.core.exceptions import BadRequestError, NotFoundError
from app.core.logging import logger


# ─────────────────────────────────────────
# BARCHA KITOBLAR (login kerak)
# ─────────────────────────────────────────

async def get_published_books(
    db: AsyncSession,
    page: int = 1,
    limit: int = 10,
) -> BookListResponse:
    books = await book_repo.get_published(db)

    start = (page - 1) * limit
    end   = start + limit
    paginated = books[start:end]

    logger.info(
        f"Kitoblar olindi: "
        f"total={len(books)} "
        f"page={page}"
    )

    return BookListResponse(
        items=[BookResponse.model_validate(b) for b in paginated],
        total=len(books),
    )


# ─────────────────────────────────────────
# KATEGORIYA BO'YICHA
# ─────────────────────────────────────────

async def get_by_category(
    category: BookCategory,
    db: AsyncSession,
    page: int = 1,
    limit: int = 10,
) -> BookListResponse:
    books = await book_repo.get_by_category(category, db)

    start = (page - 1) * limit
    end   = start + limit
    paginated = books[start:end]

    return BookListResponse(
        items=[BookResponse.model_validate(b) for b in paginated],
        total=len(books),
    )


# ─────────────────────────────────────────
# BITTA KITOB
# ─────────────────────────────────────────

async def get_book(
    book_id: uuid.UUID,
    db: AsyncSession,
) -> BookResponse:
    book = await book_repo.get_by_id(book_id, db)
    if not book:
        raise NotFoundError("Kitob topilmadi")
    if not book.is_published:
        raise NotFoundError("Kitob topilmadi")
    return BookResponse.model_validate(book)


# ─────────────────────────────────────────
# ADMIN — YARATISH
# ─────────────────────────────────────────

async def create_book(
    data: BookCreateRequest,
    db: AsyncSession,
) -> BookResponse:
    book = await book_repo.create(data=data, db=db)
    logger.info(f"Admin kitob yaratdi: id={book.id}")
    return BookResponse.model_validate(book)


# ─────────────────────────────────────────
# ADMIN — TAHRIRLASH
# ─────────────────────────────────────────

async def update_book(
    book_id: uuid.UUID,
    data: BookUpdateRequest,
    db: AsyncSession,
) -> BookResponse:
    book = await book_repo.get_by_id(book_id, db)
    if not book:
        raise NotFoundError("Kitob topilmadi")

    if not data.model_dump(exclude_none=True):
        raise BadRequestError("O'zgartirish uchun ma'lumot yuboring")

    updated = await book_repo.update(book, data, db)
    logger.info(f"Admin kitob yangiladi: id={book_id}")
    return BookResponse.model_validate(updated)


# ─────────────────────────────────────────
# ADMIN — PUBLISH / UNPUBLISH
# ─────────────────────────────────────────

async def publish_book(
    book_id: uuid.UUID,
    db: AsyncSession,
) -> BookResponse:
    book = await book_repo.get_by_id(book_id, db)
    if not book:
        raise NotFoundError("Kitob topilmadi")

    if book.is_published:
        raise BadRequestError("Kitob allaqachon published")

    book.publish()
    await db.flush()

    logger.info(f"Kitob published: id={book_id}")
    return BookResponse.model_validate(book)


async def unpublish_book(
    book_id: uuid.UUID,
    db: AsyncSession,
) -> BookResponse:
    book = await book_repo.get_by_id(book_id, db)
    if not book:
        raise NotFoundError("Kitob topilmadi")

    if not book.is_published:
        raise BadRequestError("Kitob allaqachon unpublished")

    book.unpublish()
    await db.flush()

    logger.info(f"Kitob unpublished: id={book_id}")
    return BookResponse.model_validate(book)


# ─────────────────────────────────────────
# ADMIN — O'CHIRISH
# ─────────────────────────────────────────

async def delete_book(
    book_id: uuid.UUID,
    db: AsyncSession,
) -> dict:
    book = await book_repo.get_by_id(book_id, db)
    if not book:
        raise NotFoundError("Kitob topilmadi")

    await book_repo.delete(book, db)
    logger.info(f"Admin kitob o'chirdi: id={book_id}")
    return {"message": "Kitob muvaffaqiyatli o'chirildi"}
