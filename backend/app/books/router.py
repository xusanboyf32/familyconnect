# backend/app/books/router.py

from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.books import service
from app.books.enums import BookCategory
from app.books.schemas import (
    BookCreateRequest,
    BookListResponse,
    BookResponse,
    BookUpdateRequest,
)
from app.core.database import get_db
from app.core.deps import CurrentAdmin, CurrentUser

router = APIRouter(
    prefix="/books",
    tags=["Books"],
)


# ─────────────────────────────────────────
# LOGIN KERAK — userlar o'qiydi
# ─────────────────────────────────────────

@router.get(
    "/",
    response_model=BookListResponse,
    status_code=200,
    summary="Barcha kitoblar",
)
async def get_published_books(
    current_user: CurrentUser,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
) -> BookListResponse:
    return await service.get_published_books(
        db=db,
        page=page,
        limit=limit,
    )


@router.get(
    "/category/{category}",
    response_model=BookListResponse,
    status_code=200,
    summary="Kategoriya bo'yicha kitoblar",
)
async def get_by_category(
    category: BookCategory,
    current_user: CurrentUser,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
) -> BookListResponse:
    return await service.get_by_category(
        category=category,
        db=db,
        page=page,
        limit=limit,
    )


@router.get(
    "/{book_id}",
    response_model=BookResponse,
    status_code=200,
    summary="Bitta kitob",
)
async def get_book(
    book_id: UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> BookResponse:
    return await service.get_book(
        book_id=book_id,
        db=db,
    )


# ─────────────────────────────────────────
# ADMIN
# ─────────────────────────────────────────

@router.post(
    "/",
    response_model=BookResponse,
    status_code=201,
    summary="Kitob yuklash",
)
async def create_book(
    data: BookCreateRequest,
    current_admin: CurrentAdmin,
    db: AsyncSession = Depends(get_db),
) -> BookResponse:
    return await service.create_book(data=data, db=db)


@router.patch(
    "/{book_id}",
    response_model=BookResponse,
    status_code=200,
    summary="Kitob tahrirlash",
)
async def update_book(
    book_id: UUID,
    data: BookUpdateRequest,
    current_admin: CurrentAdmin,
    db: AsyncSession = Depends(get_db),
) -> BookResponse:
    return await service.update_book(
        book_id=book_id,
        data=data,
        db=db,
    )


@router.post(
    "/{book_id}/publish",
    response_model=BookResponse,
    status_code=200,
    summary="Kitobni publish qilish",
)
async def publish_book(
    book_id: UUID,
    current_admin: CurrentAdmin,
    db: AsyncSession = Depends(get_db),
) -> BookResponse:
    return await service.publish_book(book_id=book_id, db=db)


@router.post(
    "/{book_id}/unpublish",
    response_model=BookResponse,
    status_code=200,
    summary="Kitobni unpublish qilish",
)
async def unpublish_book(
    book_id: UUID,
    current_admin: CurrentAdmin,
    db: AsyncSession = Depends(get_db),
) -> BookResponse:
    return await service.unpublish_book(book_id=book_id, db=db)


@router.delete(
    "/{book_id}",
    status_code=200,
    summary="Kitobni o'chirish",
)
async def delete_book(
    book_id: UUID,
    current_admin: CurrentAdmin,
    db: AsyncSession = Depends(get_db),
) -> dict:
    return await service.delete_book(book_id=book_id, db=db)
