# backend/app/books/enums.py

from enum import Enum


class BookCategory(str, Enum):
    PSYCHOLOGY = "psychology"
    RELIGION   = "religion"
    LAW        = "law"
    FAMILY     = "family"


class BookLanguage(str, Enum):
    UZ = "uz"
    RU = "ru"
    EN = "en"

