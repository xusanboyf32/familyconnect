# backend/app/bookings/models.py

import uuid
from datetime import date, datetime, time, timezone

from sqlalchemy import Date, DateTime, Enum, ForeignKey, String, Text, Time
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.logging import logger
from app.core.mixins import TimestampMixin
from app.bookings.enums import BookingStatus


class Booking(TimestampMixin, Base):
    __tablename__ = "bookings"

    # --- Primary key ---
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # --- FK ---
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    specialist_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("specialists.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # --- User yuboradi ---
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone: Mapped[str] = mapped_column(String(13), nullable=False)
    purpose: Mapped[str] = mapped_column(Text, nullable=False)

    # --- Operator kiritadi ---
    confirmed_date: Mapped[date | None] = mapped_column(
        Date, nullable=True
    )
    confirmed_time: Mapped[time | None] = mapped_column(
        Time, nullable=True
    )
    location: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    room_number: Mapped[str | None] = mapped_column(
        String(50), nullable=True
    )

    # --- Avto o'chirish ---
    expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # --- Status ---
    status: Mapped[BookingStatus] = mapped_column(
        Enum(BookingStatus, name="bookingstatus"),
        nullable=False,
        default=BookingStatus.PENDING,
        index=True,
    )

    # --- Relationships ---
    user: Mapped["User"] = relationship(
        "User", backref="bookings", lazy="selectin"
    )
    specialist: Mapped["Specialist"] = relationship(
        "Specialist", backref="bookings", lazy="selectin"
    )

    def confirm(
        self,
        confirmed_date: date,
        confirmed_time: time,
        location: str,
        room_number: str,
    ) -> None:
        self.status = BookingStatus.CONFIRMED
        self.confirmed_date = confirmed_date
        self.confirmed_time = confirmed_time
        self.location = location
        self.room_number = room_number
        # Sana + 3 kun = expires_at
        self.expires_at = datetime.combine(
            confirmed_date, confirmed_time
        ).replace(tzinfo=timezone.utc)
        from datetime import timedelta
        self.expires_at += timedelta(days=3)
        logger.info(f"Booking confirmed: id={self.id}")

    def cancel(self) -> None:
        self.status = BookingStatus.CANCELLED
        logger.info(f"Booking cancelled: id={self.id}")

    def expire(self) -> None:
        self.status = BookingStatus.EXPIRED
        logger.info(f"Booking expired: id={self.id}")

    def __repr__(self) -> str:
        return (
            f"<Booking id={self.id} "
            f"status={self.status}>"
        )
