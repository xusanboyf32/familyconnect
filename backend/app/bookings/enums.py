# backend/app/bookings/enums.py

from enum import Enum


class BookingStatus(str, Enum):
    PENDING   = "pending"    # user yubordi
    CONFIRMED = "confirmed"  # operator tasdiqladi
    CANCELLED = "cancelled"  # bekor qilindi
    EXPIRED   = "expired"    # muddati o'tdi
