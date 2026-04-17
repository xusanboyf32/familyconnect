# backend/app/specialists/enums.py

from enum import Enum


class SpecialistType(str, Enum):
    PSYCHOLOGIST = "psychologist"
    IMAM         = "imam"
    LAWYER       = "lawyer"

