# backend/app/core/validators.py

import re

PHONE_REGEX = re.compile(r"^\+998\d{9}$")

COMMON_PASSWORDS = [
    "Password123!", "Admin123!", "12345678",
    "Qwerty123!", "Welcome123!", "Pakistan123!",
    "Parol12345!", "Admin12345!", "Test123456!",
]


def validate_phone_number(v: str) -> str:
    if not PHONE_REGEX.match(v):
        raise ValueError("+998XXXXXXXXX formatida kiriting (9 ta raqam)")
    return v


def validate_password_strength(v: str) -> str:
    if len(v) < 12:
        raise ValueError("Parol kamida 12 ta belgi bo'lishi kerak")
    if not any(c.isupper() for c in v):
        raise ValueError("Kamida 1 ta katta harf (A-Z) bo'lishi kerak")
    if not any(c.islower() for c in v):
        raise ValueError("Kamida 1 ta kichik harf (a-z) bo'lishi kerak")
    if not any(c.isdigit() for c in v):
        raise ValueError("Kamida 1 ta raqam (0-9) bo'lishi kerak")
    special_chars = "!@#$%^&*()_+-=[]{}|;':\",./<>?"
    if not any(c in special_chars for c in v):
        raise ValueError("Kamida 1 ta maxsus belgi bo'lishi kerak")
    if " " in v:
        raise ValueError("Parolda bo'sh joy bo'lmasin")
    if v in COMMON_PASSWORDS:
        raise ValueError("Bu parol juda oddiy, boshqa parol tanlang")
    return v


def validate_name(v: str) -> str:
    if len(v.strip()) < 2:
        raise ValueError("Ism kamida 2 ta belgi bo'lishi kerak")
    return v.strip().capitalize()

