# backend/app/books/models.py

import uuid

from sqlalchemy import Boolean, Enum, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.core.logging import logger
from app.core.mixins import SlugMixin, TimestampMixin
from app.books.enums import BookCategory


class Book(TimestampMixin, SlugMixin, Base):
    __tablename__ = "books"

    # --- Primary key ---
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # --- UZ (majburiy) ---
    title_uz: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
    )
    description_uz: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # --- RU (ixtiyoriy) ---
    title_ru: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )
    description_ru: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # --- EN (ixtiyoriy) ---
    title_en: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )
    description_en: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # --- Muallif ---
    author: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    # --- Fayllar ---
    cover_image_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )
    file_url: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )

    # --- Meta ---
    category: Mapped[BookCategory] = mapped_column(
        Enum(BookCategory, name="bookcategory"),
        nullable=False,
        index=True,
    )

    # --- Status ---
    is_published: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        index=True,
    )

    # --- Methods ---
    def get_title(self, lang: str = "uz") -> str:
        titles = {
            "uz": self.title_uz,
            "ru": self.title_ru or self.title_uz,
            "en": self.title_en or self.title_uz,
        }
        return titles.get(lang, self.title_uz)

    def get_description(self, lang: str = "uz") -> str | None:
        descriptions = {
            "uz": self.description_uz,
            "ru": self.description_ru or self.description_uz,
            "en": self.description_en or self.description_uz,
        }
        return descriptions.get(lang, self.description_uz)

    def publish(self) -> None:
        self.is_published = True
        logger.info(f"Book published: id={self.id} title={self.title_uz}")

    def unpublish(self) -> None:
        self.is_published = False
        logger.info(f"Book unpublished: id={self.id} title={self.title_uz}")

    def __repr__(self) -> str:
        return (
            f"<Book id={self.id} "
            f"title_uz={self.title_uz} "
            f"category={self.category}>"
        )