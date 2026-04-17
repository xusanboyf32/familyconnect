# backend/app/core/deps.py

"""
deps.py — Dependency Injection fayli

Vazifa:
    Har bir request kelganda "Kim bu user?" deb tekshiradi
    va router ga tayyor user ob'ektini beradi.

Qanday ishlaydi:
    1. Request header dan token oladi
    2. security.py orqali tokenni ochadi (decode)
    3. database.py orqali bazadan userni topadi
    4. Routerga tayyor user qaytaradi

Ishlatilishi:
    get_current_user       → login bo'lgan har qanday user
    get_current_specialist → faqat psixolog/imam/yurist
    require_admin          → faqat admin
"""

import uuid
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_token

security = HTTPBearer()


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    credentials_exception = UnauthorizedError(
        detail="Token yaroqsiz yoki muddati o'tgan"
    )

    try:
        token = credentials.credentials
        payload = decode_token(token)

        if payload.get("type") != "access":
            raise credentials_exception

        user_id: str = payload.get("sub")
        role: str = payload.get("role")

        if not user_id or not role:
            raise credentials_exception

    except ValueError:
        raise credentials_exception

    # Role ga qarab User yoki Specialist
    if role == "user":
        from app.users.models import User
        entity = await db.get(User, uuid.UUID(user_id))
    elif role in ["psychologist", "imam", "lawyer"]:
        from app.specialists.models import Specialist
        entity = await db.get(Specialist, uuid.UUID(user_id))
    elif role == "admin":
        from app.users.models import User
        entity = await db.get(User, uuid.UUID(user_id))
    else:
        raise credentials_exception

    if entity is None:
        raise credentials_exception

    if not entity.is_active:
        raise ForbiddenError(detail="Akkaunt bloklangan")

    if entity.is_deleted:
        raise credentials_exception

    return entity


async def get_current_specialist(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    credentials_exception = UnauthorizedError(
        detail="Token yaroqsiz yoki muddati o'tgan"
    )

    try:
        token = credentials.credentials
        payload = decode_token(token)

        if payload.get("type") != "access":
            raise credentials_exception

        user_id: str = payload.get("sub")
        role: str = payload.get("role")

        if not user_id or not role:
            raise credentials_exception

        if role not in ["psychologist", "imam", "lawyer"]:
            raise ForbiddenError(detail="Faqat mutaxassislar uchun")

    except ValueError:
        raise credentials_exception

    from app.specialists.models import Specialist
    specialist = await db.get(Specialist, uuid.UUID(user_id))

    if specialist is None:
        raise credentials_exception

    if not specialist.is_active:
        raise ForbiddenError(detail="Akkaunt bloklangan")

    if not specialist.is_verified:
        raise ForbiddenError(detail="Akkaunt tasdiqlanmagan")

    if specialist.is_deleted:
        raise credentials_exception

    return specialist


async def require_admin(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    credentials_exception = UnauthorizedError(
        detail="Token yaroqsiz yoki muddati o'tgan"
    )

    try:
        token = credentials.credentials
        payload = decode_token(token)

        if payload.get("type") != "access":
            raise credentials_exception

        user_id: str = payload.get("sub")
        role: str = payload.get("role")

        if not user_id:
            raise credentials_exception

        if role != "user":
            raise ForbiddenError(detail="Faqat admin uchun")

    except ValueError:
        raise credentials_exception

    from app.users.models import User
    user = await db.get(User, uuid.UUID(user_id))

    if user is None:
        raise credentials_exception

    if not user.is_active:
        raise ForbiddenError(detail="Akkaunt bloklangan")

    if user.is_deleted:
        raise credentials_exception

    from app.users.models import UserRole
    if user.role != UserRole.ADMIN:
        raise ForbiddenError(detail="Faqat admin uchun")

    return user


# --- Type aliases ---
CurrentUser = Annotated[object, Depends(get_current_user)]
CurrentSpecialist = Annotated[object, Depends(get_current_specialist)]
CurrentAdmin = Annotated[object, Depends(require_admin)]







