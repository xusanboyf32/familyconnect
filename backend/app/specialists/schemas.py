# backend/app/specialists/schemas.py

import uuid

from pydantic import BaseModel, EmailStr, field_validator

from app.core.validators import validate_phone_number
from app.specialists.enums import SpecialistType


# ─────────────────────────────────────────
# RESPONSE — ochiq (login shart emas)
# ─────────────────────────────────────────

class SpecialistPublicResponse(BaseModel):
    id: uuid.UUID
    first_name: str
    last_name: str
    specialist_type: SpecialistType
    bio: str | None
    experience_years: int | None
    image_url: str | None
    is_verified: bool

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────
# RESPONSE — specialist o'zi (login kerak)
# ─────────────────────────────────────────

class SpecialistPrivateResponse(BaseModel):
    id: uuid.UUID
    first_name: str
    last_name: str
    email: str
    phone: str
    username: str
    specialist_type: SpecialistType
    bio: str | None
    experience_years: int | None
    image_url: str | None
    country: str | None
    region: str | None
    district: str | None
    is_verified: bool
    is_active: bool

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────
# UPDATE — specialist o'z profilini tahrirlash
# ─────────────────────────────────────────

class SpecialistUpdateRequest(BaseModel):
    bio: str | None = None
    experience_years: int | None = None
    image_url: str | None = None
    country: str | None = None
    region: str | None = None
    district: str | None = None

    @field_validator("experience_years")
    @classmethod
    def validate_experience(cls, v: int | None) -> int | None:
        if v is None:
            return v
        if v < 0 or v > 50:
            raise ValueError("Tajriba 0 dan 50 gacha bo'lishi kerak")
        return v

    @field_validator("bio")
    @classmethod
    def validate_bio(cls, v: str | None) -> str | None:
        if v is None:
            return v
        if len(v.strip()) < 10:
            raise ValueError("Bio kamida 10 ta belgi bo'lishi kerak")
        if len(v.strip()) > 1000:
            raise ValueError("Bio 1000 ta belgidan oshmasin")
        return v.strip()

    model_config = {
        "from_attributes": True,
        "str_strip_whitespace": True,
    }


# ─────────────────────────────────────────
# CHANGE PASSWORD
# ─────────────────────────────────────────

class SpecialistChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, v: str) -> str:
        from app.core.validators import validate_password_strength
        return validate_password_strength(v)

    model_config = {"str_strip_whitespace": True}


# ─────────────────────────────────────────
# LIST RESPONSE — ro'yxat uchun
# ─────────────────────────────────────────

class SpecialistListResponse(BaseModel):
    items: list[SpecialistPublicResponse]
    total: int
