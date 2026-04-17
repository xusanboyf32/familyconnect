# backend/app/articles/schemas.py

import uuid

from pydantic import BaseModel, field_validator

from app.articles.enums import ArticleStatus


# ─────────────────────────────────────────
# RESPONSE — ochiq (login kerak)
# ─────────────────────────────────────────

class ArticleResponse(BaseModel):
    id: uuid.UUID
    specialist_id: uuid.UUID
    title_uz: str
    content_uz: str
    title_ru: str | None
    content_ru: str | None
    title_en: str | None
    content_en: str | None
    image_url: str | None
    status: ArticleStatus
    slug: str

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────
# CREATE — specialist yozadi
# ─────────────────────────────────────────

class ArticleCreateRequest(BaseModel):
    title_uz: str
    content_uz: str
    title_ru: str | None = None
    content_ru: str | None = None
    title_en: str | None = None
    content_en: str | None = None
    image_url: str | None = None

    @field_validator("title_uz")
    @classmethod
    def validate_title(cls, v: str) -> str:
        if len(v.strip()) < 5:
            raise ValueError("Sarlavha kamida 5 ta belgi bo'lishi kerak")
        if len(v.strip()) > 255:
            raise ValueError("Sarlavha 255 ta belgidan oshmasin")
        return v.strip()

    @field_validator("content_uz")
    @classmethod
    def validate_content(cls, v: str) -> str:
        if len(v.strip()) < 50:
            raise ValueError("Matn kamida 50 ta belgi bo'lishi kerak")
        return v.strip()

    model_config = {
        "from_attributes": True,
        "str_strip_whitespace": True,
    }


# ─────────────────────────────────────────
# UPDATE — specialist tahrirlaydi
# ─────────────────────────────────────────

class ArticleUpdateRequest(BaseModel):
    title_uz: str | None = None
    content_uz: str | None = None
    title_ru: str | None = None
    content_ru: str | None = None
    title_en: str | None = None
    content_en: str | None = None
    image_url: str | None = None

    @field_validator("title_uz")
    @classmethod
    def validate_title(cls, v: str | None) -> str | None:
        if v is None:
            return v
        if len(v.strip()) < 5:
            raise ValueError("Sarlavha kamida 5 ta belgi bo'lishi kerak")
        return v.strip()

    @field_validator("content_uz")
    @classmethod
    def validate_content(cls, v: str | None) -> str | None:
        if v is None:
            return v
        if len(v.strip()) < 50:
            raise ValueError("Matn kamida 50 ta belgi bo'lishi kerak")
        return v.strip()

    model_config = {
        "from_attributes": True,
        "str_strip_whitespace": True,
    }


# ─────────────────────────────────────────
# LIST RESPONSE
# ─────────────────────────────────────────

class ArticleListResponse(BaseModel):
    items: list[ArticleResponse]
    total: int

