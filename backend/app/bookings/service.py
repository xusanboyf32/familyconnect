# backend/app/bookings/service.py

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.bookings import repository as booking_repo
from app.bookings.enums import BookingStatus
from app.bookings.schemas import (
    BookingCreateRequest,
    BookingListResponse,
    BookingResponse,
)
from app.core.exceptions import BadRequestError, ForbiddenError, NotFoundError
from app.core.logging import logger, mask_phone
from app.core.telegram import send_booking_notification
from app.specialists import repository as specialist_repo
from app.users.models import User


# ─────────────────────────────────────────
# BOOKING YARATISH
# ─────────────────────────────────────────

async def create_booking(
    current_user: User,
    data: BookingCreateRequest,
    db: AsyncSession,
) -> dict:

    # 1. Specialist bormi?
    specialist = await specialist_repo.get_by_id(data.specialist_id, db)
    if not specialist:
        raise NotFoundError("Mutaxassis topilmadi")

    # 2. Specialist verified?
    if not specialist.is_verified:
        raise BadRequestError("Mutaxassis hali tasdiqlanmagan")

    # 3. Specialist aktiv?
    if not specialist.is_active:
        raise BadRequestError("Mutaxassis hozirda mavjud emas")

    # 4. Booking yaratish
    booking = await booking_repo.create(
        user_id=current_user.id,
        data=data,
        db=db,
    )

    logger.info(
        f"Booking yaratildi: "
        f"id={booking.id} "
        f"user_id={current_user.id} "
        f"specialist_id={data.specialist_id} "
        f"phone={mask_phone(data.phone)}"
    )

    # 5. Bot ga xabar yuborish
    specialist_name = (
        f"{specialist.first_name} {specialist.last_name} "
        f"({specialist.specialist_type.value})"
    )

    await send_booking_notification(
        booking_id=str(booking.id),
        first_name=data.first_name,
        last_name=data.last_name,
        phone=data.phone,
        purpose=data.purpose,
        specialist_name=specialist_name,
    )

    return {
        "message": (
            "So'rovingiz qabul qilindi. "
            "Tez orada operatorlar bog'lanadi."
        ),
        "booking_id": str(booking.id),
        "status": BookingStatus.PENDING,
    }


# ─────────────────────────────────────────
# O'Z BOOKINGLARINI KO'RISH
# ─────────────────────────────────────────

async def get_my_bookings(
    current_user: User,
    db: AsyncSession,
) -> BookingListResponse:
    bookings = await booking_repo.get_by_user(current_user.id, db)

    logger.info(
        f"Bookings olindi: "
        f"user_id={current_user.id} "
        f"total={len(bookings)}"
    )

    return BookingListResponse(
        items=[BookingResponse.model_validate(b) for b in bookings],
        total=len(bookings),
    )


# ─────────────────────────────────────────
# BITTA BOOKING — TICKET
# ─────────────────────────────────────────

async def get_booking(
    booking_id: uuid.UUID,
    current_user: User,
    db: AsyncSession,
) -> BookingResponse:

    booking = await booking_repo.get_by_id(booking_id, db)

    # Topildimi?
    if not booking:
        raise NotFoundError("Booking topilmadi")

    # Faqat o'z bookingi
    if booking.user_id != current_user.id:
        raise ForbiddenError("Bu booking sizga tegishli emas")

    return BookingResponse.model_validate(booking)


# ─────────────────────────────────────────
# BEKOR QILISH
# ─────────────────────────────────────────

async def cancel_booking(
    booking_id: uuid.UUID,
    current_user: User,
    db: AsyncSession,
) -> dict:

    booking = await booking_repo.get_by_id(booking_id, db)

    # Topildimi?
    if not booking:
        raise NotFoundError("Booking topilmadi")

    # Faqat o'z bookingi
    if booking.user_id != current_user.id:
        raise ForbiddenError("Bu booking sizga tegishli emas")

    # Allaqachon bekor qilinganmi?
    if booking.status == BookingStatus.CANCELLED:
        raise BadRequestError("Booking allaqachon bekor qilingan")

    # Muddati o'tganmi?
    if booking.status == BookingStatus.EXPIRED:
        raise BadRequestError("Booking muddati o'tgan, bekor qilib bo'lmaydi")

    # Tasdiqlangan booking bekor qilinsa log
    if booking.status == BookingStatus.CONFIRMED:
        logger.warning(
            f"Tasdiqlangan booking bekor qilindi: "
            f"id={booking_id} "
            f"user_id={current_user.id}"
        )

    booking.cancel()
    await db.flush()

    logger.info(
        f"Booking bekor qilindi: "
        f"id={booking_id} "
        f"user_id={current_user.id}"
    )

    return {"message": "Booking muvaffaqiyatli bekor qilindi"}


# ─────────────────────────────────────────
# AVTO EXPIRE — MUDDATI O'TGANLAR
# ─────────────────────────────────────────

async def expire_old_bookings(db: AsyncSession) -> None:
    bookings = await booking_repo.get_expired_bookings(db)

    if not bookings:
        return

    for booking in bookings:
        booking.expire()

    await db.flush()

    logger.info(
        f"Expired bookings: {len(bookings)} ta avtomatik o'chirildi"
    )
