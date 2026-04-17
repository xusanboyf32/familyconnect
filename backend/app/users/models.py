# backend/app/users/models.py

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.core.logging import logger
from app.core.mixins import TimestampMixin


class User(TimestampMixin, Base):
    __tablename__ = "users"

    # --- Primary key ---
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # --- Auth ---
    phone: Mapped[str] = mapped_column(
        String(13),
        unique=True,
        nullable=False,
        index=True,
    )
    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    # --- Sign up da majburiy ---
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

    # --- Profilida keyinchalik ---
    image_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    # --- Status ---
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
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

    def soft_delete(self) -> None:
        logger.info(f"User soft deleted: id={self.id} phone={self.phone}")
        self.is_deleted = True
        self.is_active = False

    def update_last_login(self) -> None:
        from datetime import timezone
        self.last_login = datetime.now(timezone.utc)
        logger.info(f"User last_login updated: id={self.id}")

    def __repr__(self) -> str:
        return (
            f"<User id={self.id} "
            f"phone={self.phone} "
            f"email={self.email}>"
        )
