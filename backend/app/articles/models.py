# backend/app/articles/models.py

import uuid

from sqlalchemy import Enum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.logging import logger
from app.core.mixins import SlugMixin, TimestampMixin
from app.articles.enums import ArticleStatus


class Article(TimestampMixin, SlugMixin, Base):
    __tablename__ = "articles"

    # --- Primary key ---
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # --- FK → Specialist ---
    specialist_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("specialists.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # --- UZ (majburiy) ---
    title_uz: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    content_uz: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    # --- RU (ixtiyoriy) ---
    title_ru: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )
    content_ru: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # --- EN (ixtiyoriy) ---
    title_en: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )
    content_en: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # --- Cover image ---
    image_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    # --- Status ---
    status: Mapped[ArticleStatus] = mapped_column(
        Enum(ArticleStatus, name="articlestatus"),
        nullable=False,
        default=ArticleStatus.DRAFT,
        index=True,
    )

    # --- Relationships ---
    specialist: Mapped["Specialist"] = relationship(
        "Specialist",
        backref="articles",
        lazy="selectin",
    )

    # --- Methods ---
    def get_title(self, lang: str = "uz") -> str:
        titles = {
            "uz": self.title_uz,
            "ru": self.title_ru or self.title_uz,
            "en": self.title_en or self.title_uz,
        }
        return titles.get(lang, self.title_uz)

    def get_content(self, lang: str = "uz") -> str:
        contents = {
            "uz": self.content_uz,
            "ru": self.content_ru or self.content_uz,
            "en": self.content_en or self.content_uz,
        }
        return contents.get(lang, self.content_uz)

    def publish(self) -> None:
        self.status = ArticleStatus.PUBLISHED
        logger.info(f"Article published: id={self.id} title={self.title_uz}")

    def unpublish(self) -> None:
        self.status = ArticleStatus.DRAFT
        logger.info(f"Article unpublished: id={self.id} title={self.title_uz}")

    def __repr__(self) -> str:
        return (
            f"<Article id={self.id} "
            f"title_uz={self.title_uz} "
            f"status={self.status}>"
        )