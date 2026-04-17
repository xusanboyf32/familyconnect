# backend/app/bookings/repository.py

import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.bookings.enums import BookingStatus
from app.bookings.models import Booking
from app.core.logging import logger


async def get_by_id(
    booking_id: uuid.UUID,
    db: AsyncSession,
) -> Booking | None:
    result = await db.execute(
        select(Booking).where(Booking.id == booking_id)
    )
    return result.scalar_one_or_none()


async def get_by_user(
    user_id: uuid.UUID,
    db: AsyncSession,
) -> list[Booking]:
    result = await db.execute(
        select(Booking).where(
            Booking.user_id == user_id,
        ).order_by(Booking.created_at.desc())
    )
    return list(result.scalars().all())


async def get_confirmed_bookings(
    db: AsyncSession,
) -> list[Booking]:
    result = await db.execute(
        select(Booking).where(
            Booking.status == BookingStatus.CONFIRMED,
        ).order_by(Booking.confirmed_date.asc())
    )
    return list(result.scalars().all())


async def get_expired_bookings(
    db: AsyncSession,
) -> list[Booking]:
    now = datetime.now(timezone.utc)
    result = await db.execute(
        select(Booking).where(
            Booking.status == BookingStatus.CONFIRMED,
            Booking.expires_at < now,
        )
    )
    return list(result.scalars().all())


async def create(
    user_id: uuid.UUID,
    data,
    db: AsyncSession,
) -> Booking:
    booking = Booking(
        user_id=user_id,
        specialist_id=data.specialist_id,
        first_name=data.first_name,
        last_name=data.last_name,
        phone=data.phone,
        purpose=data.purpose,
    )
    db.add(booking)
    await db.flush()
    logger.info(
        f"Booking yaratildi: "
        f"id={booking.id} "
        f"user_id={user_id} "
        f"specialist_id={data.specialist_id}"
    )
    return booking
