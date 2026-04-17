# backend/app/books/schemas.py

import uuid

from pydantic import BaseModel, field_validator

from app.books.enums import BookCategory, BookLanguage


# ─────────────────────────────────────────
# RESPONSE
# ─────────────────────────────────────────

class BookResponse(BaseModel):
    id: uuid.UUID
    title_uz: str
    description_uz: str | None
    title_ru: str | None
    description_ru: str | None
    title_en: str | None
    description_en: str | None
    author: str
    cover_image_url: str | None
    file_url: str
    category: BookCategory
    is_published: bool
    slug: str

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────
# CREATE — admin yuklaydi
# ─────────────────────────────────────────

class BookCreateRequest(BaseModel):
    title_uz: str
    description_uz: str | None = None
    title_ru: str | None = None
    description_ru: str | None = None
    title_en: str | None = None
    description_en: str | None = None
    author: str
    cover_image_url: str | None = None
    file_url: str
    category: BookCategory

    @field_validator("title_uz")
    @classmethod
    def validate_title(cls, v: str) -> str:
        if len(v.strip()) < 2:
            raise ValueError("Kitob nomi kamida 2 ta belgi bo'lishi kerak")
        if len(v.strip()) > 255:
            raise ValueError("Kitob nomi 255 ta belgidan oshmasin")
        return v.strip()

    @field_validator("author")
    @classmethod
    def validate_author(cls, v: str) -> str:
        if len(v.strip()) < 2:
            raise ValueError("Muallif ismi kamida 2 ta belgi bo'lishi kerak")
        return v.strip()

    @field_validator("file_url")
    @classmethod
    def validate_file_url(cls, v: str) -> str:
        if not v.startswith("http"):
            raise ValueError("Fayl URL to'g'ri formatda bo'lishi kerak")
        return v.strip()

    model_config = {
        "from_attributes": True,
        "str_strip_whitespace": True,
    }


# ─────────────────────────────────────────
# UPDATE — admin tahrirlaydi
# ─────────────────────────────────────────

class BookUpdateRequest(BaseModel):
    title_uz: str | None = None
    description_uz: str | None = None
    title_ru: str | None = None
    description_ru: str | None = None
    title_en: str | None = None
    description_en: str | None = None
    author: str | None = None
    cover_image_url: str | None = None
    file_url: str | None = None
    category: BookCategory | None = None

    @field_validator("title_uz")
    @classmethod
    def validate_title(cls, v: str | None) -> str | None:
        if v is None:
            return v
        if len(v.strip()) < 2:
            raise ValueError("Kitob nomi kamida 2 ta belgi bo'lishi kerak")
        return v.strip()

    model_config = {
        "from_attributes": True,
        "str_strip_whitespace": True,
    }


# ─────────────────────────────────────────
# LIST RESPONSE
# ─────────────────────────────────────────

class BookListResponse(BaseModel):
    items: list[BookResponse]
    total: int