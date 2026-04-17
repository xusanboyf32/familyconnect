# backend/app/users/schemas.py

import uuid

from pydantic import BaseModel, EmailStr, field_validator

from app.core.validators import validate_phone_number


# ─────────────────────────────────────────
# RESPONSE — profilni ko'rish
# ─────────────────────────────────────────

class UserResponse(BaseModel):
    id: uuid.UUID
    first_name: str
    last_name: str
    email: str
    phone: str
    image_url: str | None
    is_active: bool

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────
# UPDATE — profilni tahrirlash
# ─────────────────────────────────────────

class UserUpdateRequest(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    image_url: str | None = None

    @field_validator("first_name", "last_name")
    @classmethod
    def validate_name(cls, v: str | None) -> str | None:
        if v is None:
            return v
        if len(v.strip()) < 2:
            raise ValueError("Ism kamida 2 ta belgi bo'lishi kerak")
        return v.strip().capitalize()

    model_config = {
        "from_attributes": True,
        "str_strip_whitespace": True,
    }


# ─────────────────────────────────────────
# CHANGE PASSWORD
# ─────────────────────────────────────────

class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, v: str) -> str:
        from app.core.validators import validate_password_strength
        return validate_password_strength(v)

    model_config = {"str_strip_whitespace": True}
