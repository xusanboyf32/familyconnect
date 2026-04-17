# backend/app/auth/schemas.py

from pydantic import BaseModel, EmailStr, field_validator

from app.core.validators import (
    validate_name,
    validate_password_strength,
    validate_phone_number,
)


# ─────────────────────────────────────────
# BASE — phone takrorlanmasin (DRY)
# ─────────────────────────────────────────

class PhoneValidatedModel(BaseModel):
    phone: str

    @field_validator("phone")
    @classmethod
    def check_phone(cls, v: str) -> str:
        return validate_phone_number(v)

    model_config = {"str_strip_whitespace": True}


# ─────────────────────────────────────────
# USER REGISTER
# ─────────────────────────────────────────

class UserRegisterRequest(PhoneValidatedModel):
    first_name: str
    last_name: str
    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def check_password(cls, v: str) -> str:
        return validate_password_strength(v)

    @field_validator("first_name", "last_name")
    @classmethod
    def check_name(cls, v: str) -> str:
        return validate_name(v)


# ─────────────────────────────────────────
# USER LOGIN
# ─────────────────────────────────────────

class UserLoginRequest(PhoneValidatedModel):
    password: str


# ─────────────────────────────────────────
# SPECIALIST LOGIN
# ─────────────────────────────────────────

class SpecialistLoginRequest(BaseModel):
    username: str
    password: str

    @field_validator("username")
    @classmethod
    def check_username(cls, v: str) -> str:
        if len(v.strip()) < 3:
            raise ValueError("Username kamida 3 ta belgi bo'lishi kerak")
        return v.strip().lower()

    model_config = {"str_strip_whitespace": True}


# ─────────────────────────────────────────
# TOKEN RESPONSE
# ─────────────────────────────────────────

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


# ─────────────────────────────────────────
# REFRESH TOKEN
# ─────────────────────────────────────────

class RefreshTokenRequest(BaseModel):
    refresh_token: str
