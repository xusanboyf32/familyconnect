# backend/app/bookings/router.py

from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.bookings import service
from app.bookings.schemas import (
    BookingCreateRequest,
    BookingListResponse,
    BookingResponse,
)
from app.core.database import get_db
from app.core.deps import CurrentUser

router = APIRouter(
    prefix="/bookings",
    tags=["Bookings"],
)


# ─────────────────────────────────────────
# BOOKING YARATISH
# ─────────────────────────────────────────

@router.post(
    "/",
    status_code=201,
    summary="Booking yaratish (so'rov yuborish)",
)
async def create_booking(
    data: BookingCreateRequest,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> dict:
    return await service.create_booking(
        current_user=current_user,
        data=data,
        db=db,
    )


# ─────────────────────────────────────────
# O'Z BOOKINGLARINI KO'RISH
# ─────────────────────────────────────────

@router.get(
    "/my",
    response_model=BookingListResponse,
    status_code=200,
    summary="O'z bookinglarini ko'rish",
)
async def get_my_bookings(
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> BookingListResponse:
    return await service.get_my_bookings(
        current_user=current_user,
        db=db,
    )


# ─────────────────────────────────────────
# BITTA BOOKING — TICKET
# ─────────────────────────────────────────

@router.get(
    "/{booking_id}",
    response_model=BookingResponse,
    status_code=200,
    summary="Bitta booking (ticket)",
)
async def get_booking(
    booking_id: UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> BookingResponse:
    return await service.get_booking(
        booking_id=booking_id,
        current_user=current_user,
        db=db,
    )


# ─────────────────────────────────────────
# BEKOR QILISH
# ─────────────────────────────────────────

@router.patch(
    "/{booking_id}/cancel",
    status_code=200,
    summary="Bookingni bekor qilish",
)
async def cancel_booking(
    booking_id: UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> dict:
    return await service.cancel_booking(
        booking_id=booking_id,
        current_user=current_user,
        db=db,
    )