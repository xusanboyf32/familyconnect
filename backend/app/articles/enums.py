# backend/app/articles/enums.py

from enum import Enum


class ArticleStatus(str, Enum):
    DRAFT     = "draft"
    PUBLISHED = "published"


class ArticleLanguage(str, Enum):
    UZ = "uz"
    RU = "ru"
    EN = "en"
