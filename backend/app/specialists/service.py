# backend/app/specialists/service.py

import json
import uuid

import redis.asyncio as aioredis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import BadRequestError, ForbiddenError, NotFoundError
from app.core.logging import logger
from app.core.security import hash_password, verify_password
from app.specialists import repository as specialist_repo
from app.specialists.enums import SpecialistType
from app.specialists.models import Specialist
from app.specialists.schemas import (
    SpecialistChangePasswordRequest,
    SpecialistListResponse,
    SpecialistPrivateResponse,
    SpecialistPublicResponse,
    SpecialistUpdateRequest,
)


# ─────────────────────────────────────────
# REDIS CACHE
# ─────────────────────────────────────────

CACHE_TTL     = 60 * 5   # 5 daqiqa
CACHE_PREFIX  = "specialists:"


async def get_redis() -> aioredis.Redis:
    return await aioredis.from_url(
        settings.REDIS_URL,
        encoding="utf-8",
        decode_responses=True,
    )


async def get_cache(key: str) -> list | None:
    try:
        redis = await get_redis()
        data = await redis.get(f"{CACHE_PREFIX}{key}")
        if data:
            logger.info(f"Cache hit: key={key}")
            return json.loads(data)
        return None
    except Exception as e:
        logger.error(f"Cache get xato: {str(e)}")
        return None


async def set_cache(key: str, data: list) -> None:
    try:
        redis = await get_redis()
        await redis.setex(
            f"{CACHE_PREFIX}{key}",
            CACHE_TTL,
            json.dumps(data),
        )
        logger.info(f"Cache set: key={key}")
    except Exception as e:
        logger.error(f"Cache set xato: {str(e)}")


async def clear_cache() -> None:
    try:
        redis = await get_redis()
        keys = await redis.keys(f"{CACHE_PREFIX}*")
        if keys:
            await redis.delete(*keys)
            logger.info(f"Cache tozalandi: {len(keys)} ta kalit")
    except Exception as e:
        logger.error(f"Cache clear xato: {str(e)}")


# ─────────────────────────────────────────
# BARCHA SPECIALISTS (pagination + cache)
# ─────────────────────────────────────────

async def get_all_specialists(
    db: AsyncSession,
    page: int = 1,
    limit: int = 10,
) -> SpecialistListResponse:

    # Cache tekshirish
    cache_key = f"all:page={page}:limit={limit}"
    cached = await get_cache(cache_key)
    if cached:
        return SpecialistListResponse(
            items=cached,
            total=len(cached),
        )

    # DB dan olish
    specialists = await specialist_repo.get_all_verified(db)

    # Pagination
    start = (page - 1) * limit
    end   = start + limit
    paginated = specialists[start:end]

    items = [
        SpecialistPublicResponse.model_validate(s).model_dump()
        for s in paginated
    ]

    # Cache ga saqlash
    await set_cache(cache_key, items)

    logger.info(
        f"Specialists olindi: "
        f"total={len(specialists)} "
        f"page={page} limit={limit}"
    )

    return SpecialistListResponse(
        items=[SpecialistPublicResponse.model_validate(s) for s in paginated],
        total=len(specialists),
    )


# ─────────────────────────────────────────
# TYPE BO'YICHA (pagination + cache)
# ─────────────────────────────────────────

async def get_by_type(
    specialist_type: SpecialistType,
    db: AsyncSession,
    page: int = 1,
    limit: int = 10,
) -> SpecialistListResponse:

    # Cache tekshirish
    cache_key = f"type={specialist_type.value}:page={page}:limit={limit}"
    cached = await get_cache(cache_key)
    if cached:
        return SpecialistListResponse(
            items=cached,
            total=len(cached),
        )

    # DB dan olish
    specialists = await specialist_repo.get_by_type(specialist_type, db)

    # Pagination
    start = (page - 1) * limit
    end   = start + limit
    paginated = specialists[start:end]

    items = [
        SpecialistPublicResponse.model_validate(s).model_dump()
        for s in paginated
    ]

    # Cache ga saqlash
    await set_cache(cache_key, items)

    logger.info(
        f"Specialists type={specialist_type.value}: "
        f"total={len(specialists)} "
        f"page={page} limit={limit}"
    )

    return SpecialistListResponse(
        items=[SpecialistPublicResponse.model_validate(s) for s in paginated],
        total=len(specialists),
    )


# ─────────────────────────────────────────
# BITTA SPECIALIST (cache)
# ─────────────────────────────────────────

async def get_specialist(
    specialist_id: uuid.UUID,
    db: AsyncSession,
) -> SpecialistPublicResponse:

    # Cache tekshirish
    cache_key = f"id={specialist_id}"
    cached = await get_cache(cache_key)
    if cached:
        return SpecialistPublicResponse(**cached[0])

    specialist = await specialist_repo.get_by_id(specialist_id, db)
    if not specialist:
        raise NotFoundError("Mutaxassis topilmadi")

    # Cache ga saqlash
    await set_cache(
        cache_key,
        [SpecialistPublicResponse.model_validate(specialist).model_dump()],
    )

    return SpecialistPublicResponse.model_validate(specialist)


# ─────────────────────────────────────────
# O'Z PROFILI
# ─────────────────────────────────────────

async def get_my_profile(
    current_specialist: Specialist,
) -> SpecialistPrivateResponse:
    logger.info(f"Specialist profil ko'rildi: id={current_specialist.id}")
    return SpecialistPrivateResponse.model_validate(current_specialist)


# ─────────────────────────────────────────
# PROFIL TAHRIRLASH
# ─────────────────────────────────────────

async def update_profile(
    current_specialist: Specialist,
    data: SpecialistUpdateRequest,
    db: AsyncSession,
) -> SpecialistPrivateResponse:

    if not data.model_dump(exclude_none=True):
        raise BadRequestError("O'zgartirish uchun ma'lumot yuboring")

    updated = await specialist_repo.update_profile(
        specialist=current_specialist,
        data=data,
        db=db,
    )

    # Cache tozalash
    await clear_cache()

    logger.info(f"Specialist profil yangilandi: id={current_specialist.id}")
    return SpecialistPrivateResponse.model_validate(updated)


# ─────────────────────────────────────────
# PAROL O'ZGARTIRISH
# ─────────────────────────────────────────

async def change_password(
    current_specialist: Specialist,
    data: SpecialistChangePasswordRequest,
    db: AsyncSession,
) -> dict:

    # 1. Eski parol to'g'rimi?
    if not verify_password(data.old_password, current_specialist.password_hash):
        logger.warning(
            f"Specialist parol xato: id={current_specialist.id}"
        )
        raise BadRequestError("Eski parol noto'g'ri")

    # 2. Yangi = eski emas?
    if verify_password(data.new_password, current_specialist.password_hash):
        raise BadRequestError(
            "Yangi parol eski parol bilan bir xil bo'lmasin"
        )

    await specialist_repo.update_password(
        specialist=current_specialist,
        new_password_hash=hash_password(data.new_password),
        db=db,
    )

    logger.info(
        f"Specialist parol o'zgartirildi: id={current_specialist.id}"
    )
    return {"message": "Parol muvaffaqiyatli o'zgartirildi"}


# ─────────────────────────────────────────
# ADMIN — VERIFY
# ─────────────────────────────────────────

async def verify_specialist(
    specialist_id: uuid.UUID,
    db: AsyncSession,
) -> SpecialistPublicResponse:

    specialist = await specialist_repo.get_by_id(specialist_id, db)
    if not specialist:
        raise NotFoundError("Mutaxassis topilmadi")

    if specialist.is_verified:
        raise BadRequestError("Mutaxassis allaqachon tasdiqlangan")

    await specialist_repo.verify_specialist(specialist, db)

    # Cache tozalash
    await clear_cache()

    logger.info(f"Specialist verified: id={specialist_id}")
    return SpecialistPublicResponse.model_validate(specialist)

