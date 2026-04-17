# backend/app/bookings/schemas.py

import uuid
from datetime import date, time

from pydantic import BaseModel, field_validator

from app.bookings.enums import BookingStatus
from app.core.validators import validate_phone_number


# ─────────────────────────────────────────
# CREATE — user yuboradi
# ─────────────────────────────────────────

class BookingCreateRequest(BaseModel):
    specialist_id: uuid.UUID
    first_name: str
    last_name: str
    phone: str
    purpose: str

    @field_validator("phone")
    @classmethod
    def check_phone(cls, v: str) -> str:
        return validate_phone_number(v)

    @field_validator("first_name", "last_name")
    @classmethod
    def check_name(cls, v: str) -> str:
        if len(v.strip()) < 2:
            raise ValueError("Kamida 2 ta belgi bo'lishi kerak")
        return v.strip().capitalize()

    @field_validator("purpose")
    @classmethod
    def check_purpose(cls, v: str) -> str:
        if len(v.strip()) < 10:
            raise ValueError("Maqsad kamida 10 ta belgi bo'lishi kerak")
        if len(v.strip()) > 500:
            raise ValueError("Maqsad 500 ta belgidan oshmasin")
        return v.strip()

    model_config = {"str_strip_whitespace": True}


# ─────────────────────────────────────────
# RESPONSE — user ko'radi (ticket)
# ─────────────────────────────────────────

class SpecialistShortResponse(BaseModel):
    id: uuid.UUID
    first_name: str
    last_name: str
    specialist_type: str
    image_url: str | None

    model_config = {"from_attributes": True}


class BookingResponse(BaseModel):
    id: uuid.UUID
    specialist: SpecialistShortResponse
    first_name: str
    last_name: str
    phone: str
    purpose: str
    confirmed_date: date | None
    confirmed_time: time | None
    location: str | None
    room_number: str | None
    status: BookingStatus

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────
# LIST RESPONSE
# ─────────────────────────────────────────

class BookingListResponse(BaseModel):
    items: list[BookingResponse]
    total: int