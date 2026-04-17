# backend/app/specialists/repository.py

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import logger
from app.specialists.enums import SpecialistType
from app.specialists.models import Specialist
from app.specialists.schemas import SpecialistUpdateRequest


# ─────────────────────────────────────────
# GET
# ─────────────────────────────────────────

async def get_by_id(
    specialist_id: uuid.UUID,
    db: AsyncSession,
) -> Specialist | None:
    result = await db.execute(
        select(Specialist).where(
            Specialist.id == specialist_id,
            Specialist.is_deleted == False,
        )
    )
    return result.scalar_one_or_none()


async def get_by_username(
    username: str,
    db: AsyncSession,
) -> Specialist | None:
    result = await db.execute(
        select(Specialist).where(
            Specialist.username == username,
            Specialist.is_deleted == False,
        )
    )
    return result.scalar_one_or_none()


async def get_all_verified(
    db: AsyncSession,
) -> list[Specialist]:
    result = await db.execute(
        select(Specialist).where(
            Specialist.is_verified == True,
            Specialist.is_active == True,
            Specialist.is_deleted == False,
        )
    )
    return list(result.scalars().all())


async def get_by_type(
    specialist_type: SpecialistType,
    db: AsyncSession,
) -> list[Specialist]:
    result = await db.execute(
        select(Specialist).where(
            Specialist.specialist_type == specialist_type,
            Specialist.is_verified == True,
            Specialist.is_active == True,
            Specialist.is_deleted == False,
        )
    )
    logger.info(
        f"Specialists type bo'yicha olindi: "
        f"type={specialist_type.value}"
    )
    return list(result.scalars().all())


# ─────────────────────────────────────────
# UPDATE
# ─────────────────────────────────────────

async def update_profile(
    specialist: Specialist,
    data: SpecialistUpdateRequest,
    db: AsyncSession,
) -> Specialist:
    update_data = data.model_dump(exclude_none=True)

    if not update_data:
        return specialist

    for field, value in update_data.items():
        setattr(specialist, field, value)

    await db.flush()
    logger.info(f"Specialist profil yangilandi: id={specialist.id}")
    return specialist


async def update_password(
    specialist: Specialist,
    new_password_hash: str,
    db: AsyncSession,
) -> Specialist:
    specialist.password_hash = new_password_hash
    await db.flush()
    logger.info(f"Specialist parol yangilandi: id={specialist.id}")
    return specialist


async def verify_specialist(
    specialist: Specialist,
    db: AsyncSession,
) -> Specialist:
    specialist.verify()
    await db.flush()
    logger.info(f"Specialist verified: id={specialist.id}")
    return specialist


# ─────────────────────────────────────────
# DELETE
# ─────────────────────────────────────────

async def soft_delete(
    specialist: Specialist,
    db: AsyncSession,
) -> None:
    specialist.soft_delete()
    await db.flush()
    logger.info(f"Specialist soft deleted: id={specialist.id}")
