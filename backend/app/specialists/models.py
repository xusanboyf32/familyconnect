# backend/app/specialists/models.py

import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.logging import logger
from app.core.mixins import TimestampMixin
from app.specialists.enums import SpecialistType


class Specialist(TimestampMixin, Base):
    __tablename__ = "specialists"

    # --- Primary key ---
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # --- FK → User ---
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )

    # --- Admin beradi ---
    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
    )
    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    first_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    last_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )
    phone: Mapped[str] = mapped_column(
        String(13),
        unique=True,
        nullable=False,
        index=True,
    )
    specialist_type: Mapped[SpecialistType] = mapped_column(
        Enum(SpecialistType, name="specialisttype"),
        nullable=False,
        index=True,
    )

    # --- Keyinchalik to'ldiradi ---
    bio: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    experience_years: Mapped[int | None] = mapped_column(
        nullable=True,
    )
    image_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )
    country: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )
    region: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )
    district: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    # --- Status ---
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )
    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        index=True,
    )
    is_deleted: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        index=True,
    )

    # --- Tracking ---
    last_login: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # --- Relationships ---
    user: Mapped["User"] = relationship(
        "User",
        backref="specialist",
        lazy="selectin",
    )

    # telegram uchun
    telegram_chat_id: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    def soft_delete(self) -> None:
        logger.info(f"Specialist soft deleted: id={self.id} username={self.username}")
        self.is_deleted = True
        self.is_active = False

    def verify(self) -> None:
        self.is_verified = True
        logger.info(f"Specialist verified: id={self.id} username={self.username}")

    def update_last_login(self) -> None:
        self.last_login = datetime.now(timezone.utc)
        logger.info(f"Specialist last_login updated: id={self.id}")

    def __repr__(self) -> str:
        return (
            f"<Specialist id={self.id} "
            f"username={self.username} "
            f"type={self.specialist_type}>"
        )


