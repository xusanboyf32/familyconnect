# backend/app/books/repository.py

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.books.enums import BookCategory
from app.books.models import Book
from app.books.schemas import BookCreateRequest, BookUpdateRequest
from app.core.logging import logger


# ─────────────────────────────────────────
# GET
# ─────────────────────────────────────────

async def get_by_id(
    book_id: uuid.UUID,
    db: AsyncSession,
) -> Book | None:
    result = await db.execute(
        select(Book).where(Book.id == book_id)
    )
    return result.scalar_one_or_none()


async def get_published(
    db: AsyncSession,
) -> list[Book]:
    result = await db.execute(
        select(Book).where(
            Book.is_published == True,
        ).order_by(Book.created_at.desc())
    )
    return list(result.scalars().all())


async def get_by_category(
    category: BookCategory,
    db: AsyncSession,
) -> list[Book]:
    result = await db.execute(
        select(Book).where(
            Book.category == category,
            Book.is_published == True,
        ).order_by(Book.created_at.desc())
    )
    return list(result.scalars().all())


# ─────────────────────────────────────────
# CREATE
# ─────────────────────────────────────────

async def create(
    data: BookCreateRequest,
    db: AsyncSession,
) -> Book:
    book = Book(
        title_uz=data.title_uz,
        description_uz=data.description_uz,
        title_ru=data.title_ru,
        description_ru=data.description_ru,
        title_en=data.title_en,
        description_en=data.description_en,
        author=data.author,
        cover_image_url=data.cover_image_url,
        file_url=data.file_url,
        category=data.category,
    )
    book.slug = book.generate_slug(data.title_uz)
    db.add(book)
    await db.flush()
    logger.info(f"Kitob yaratildi: id={book.id} title={book.title_uz}")
    return book


# ─────────────────────────────────────────
# UPDATE
# ─────────────────────────────────────────

async def update(
    book: Book,
    data: BookUpdateRequest,
    db: AsyncSession,
) -> Book:
    update_data = data.model_dump(exclude_none=True)

    if not update_data:
        return book

    for field, value in update_data.items():
        setattr(book, field, value)

    await db.flush()
    logger.info(f"Kitob yangilandi: id={book.id}")
    return book


# ─────────────────────────────────────────
# DELETE
# ─────────────────────────────────────────

async def delete(
    book: Book,
    db: AsyncSession,
) -> None:
    await db.delete(book)
    await db.flush()
    logger.info(f"Kitob o'chirildi: id={book.id}")
