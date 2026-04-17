# backend/app/users/repository.py

import uuid

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import logger
from app.users.models import User
from app.users.schemas import UserUpdateRequest


# ─────────────────────────────────────────
# GET
# ─────────────────────────────────────────

async def get_by_id(
    user_id: uuid.UUID,
    db: AsyncSession,
) -> User | None:
    result = await db.execute(
        select(User).where(
            User.id == user_id,
            User.is_deleted == False,
        )
    )
    return result.scalar_one_or_none()


async def get_by_phone(
    phone: str,
    db: AsyncSession,
) -> User | None:
    result = await db.execute(
        select(User).where(
            User.phone == phone,
            User.is_deleted == False,
        )
    )
    return result.scalar_one_or_none()


async def get_by_email(
    email: str,
    db: AsyncSession,
) -> User | None:
    result = await db.execute(
        select(User).where(
            User.email == email,
            User.is_deleted == False,
        )
    )
    return result.scalar_one_or_none()


# ─────────────────────────────────────────
# UPDATE
# ─────────────────────────────────────────

async def update_profile(
    user: User,
    data: UserUpdateRequest,
    db: AsyncSession,
) -> User:
    # Faqat yuborilgan fieldlarni yangilash
    update_data = data.model_dump(exclude_none=True)

    if not update_data:
        return user

    for field, value in update_data.items():
        setattr(user, field, value)

    await db.flush()

    logger.info(f"User profil yangilandi: id={user.id}")

    return user


async def update_password(
    user: User,
    new_password_hash: str,
    db: AsyncSession,
) -> User:
    user.password_hash = new_password_hash
    await db.flush()
    logger.info(f"User parol yangilandi: id={user.id}")
    return user


# ─────────────────────────────────────────
# DELETE
# ─────────────────────────────────────────

async def soft_delete(
    user: User,
    db: AsyncSession,
) -> None:
    user.soft_delete()
    await db.flush()
    logger.info(f"User soft deleted: id={user.id}")
