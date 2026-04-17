# backend/app/auth/service.py

import secrets
import string

import redis.asyncio as aioredis
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import BadRequestError, ConflictError, UnauthorizedError
from app.core.logging import logger, mask_email, mask_phone
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.auth.schemas import (
    RefreshTokenRequest,
    SpecialistLoginRequest,
    TokenResponse,
    UserLoginRequest,
    UserRegisterRequest,
)
from app.users.models import User
from app.specialists.models import Specialist


# ─────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────

MAX_LOGIN_ATTEMPTS = 5
BLOCK_TIME_SECONDS = 60 * 15
ATTEMPT_KEY_PREFIX = "login_attempts:"
BLOCK_KEY_PREFIX   = "login_blocked:"


# ─────────────────────────────────────────
# REDIS
# ─────────────────────────────────────────

async def get_redis() -> aioredis.Redis:
    return await aioredis.from_url(
        settings.REDIS_URL,
        encoding="utf-8",
        decode_responses=True,
    )


async def is_blocked(key: str) -> bool:
    redis = await get_redis()
    blocked = await redis.exists(f"{BLOCK_KEY_PREFIX}{key}") == 1
    if blocked:
        logger.warning(f"Redis: bloklangan: key={mask_phone(key)}")
    return blocked


async def increment_attempts(key: str) -> int:
    redis = await get_redis()
    attempts = await redis.incr(f"{ATTEMPT_KEY_PREFIX}{key}")
    await redis.expire(f"{ATTEMPT_KEY_PREFIX}{key}", BLOCK_TIME_SECONDS)
    logger.warning(
        f"Redis: xato urinish: key={mask_phone(key)} "
        f"urinish={attempts}/{MAX_LOGIN_ATTEMPTS}"
    )
    return attempts


async def block_key(key: str) -> None:
    redis = await get_redis()
    await redis.setex(f"{BLOCK_KEY_PREFIX}{key}", BLOCK_TIME_SECONDS, "1")
    await redis.delete(f"{ATTEMPT_KEY_PREFIX}{key}")
    logger.critical(
        f"Redis: kalit bloklandi: key={mask_phone(key)} "
        f"muddat={BLOCK_TIME_SECONDS // 60} daqiqa"
    )


async def reset_attempts(key: str) -> None:
    redis = await get_redis()
    await redis.delete(f"{ATTEMPT_KEY_PREFIX}{key}")
    await redis.delete(f"{BLOCK_KEY_PREFIX}{key}")
    logger.info(f"Redis: urinishlar tozalandi: key={mask_phone(key)}")


# ─────────────────────────────────────────
# PAROL GENERATOR
# ─────────────────────────────────────────

def generate_strong_password() -> str:
    alphabet = (
        string.ascii_uppercase +
        string.ascii_lowercase +
        string.digits +
        "!@#$%^&*"
    )
    while True:
        password = "".join(secrets.choice(alphabet) for _ in range(16))
        if (
            any(c.isupper() for c in password) and
            any(c.islower() for c in password) and
            any(c.isdigit() for c in password) and
            any(c in "!@#$%^&*" for c in password)
        ):
            return password


# ─────────────────────────────────────────
# USER REGISTER
# ─────────────────────────────────────────

async def register(
    data: UserRegisterRequest,
    db: AsyncSession,
) -> dict:
    logger.info(
        f"Register urinishi: "
        f"phone={mask_phone(data.phone)} "
        f"email={mask_email(data.email)}"
    )

    # 1. Email band emasmi?
    result = await db.execute(
        select(User).where(User.email == data.email)
    )
    if result.scalar_one_or_none():
        logger.warning(f"Register: email band: {mask_email(data.email)}")
        raise ConflictError("Bu email allaqachon ro'yxatdan o'tgan")

    # 2. Phone band emasmi?
    result = await db.execute(
        select(User).where(User.phone == data.phone)
    )
    if result.scalar_one_or_none():
        logger.warning(f"Register: phone band: {mask_phone(data.phone)}")
        raise ConflictError("Bu telefon raqam allaqachon ro'yxatdan o'tgan")

    # 3. User yaratish
    user = User(
        first_name=data.first_name,
        last_name=data.last_name,
        email=data.email,
        phone=data.phone,
        password_hash=hash_password(data.password),
    )
    db.add(user)
    await db.flush()

    logger.info(
        f"Yangi user yaratildi: "
        f"id={user.id} "
        f"phone={mask_phone(user.phone)}"
    )

    # 4. Tokenlar
    access_token = create_access_token({"sub": str(user.id), "role": "user"})
    refresh_token = create_refresh_token({"sub": str(user.id), "role": "user"})

    return {
        "message": "Muvaffaqiyatli ro'yxatdan o'tdingiz",
        "suggested_password": generate_strong_password(),
        "tokens": TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
        ),
    }


# ─────────────────────────────────────────
# USER LOGIN
# ─────────────────────────────────────────

async def login(
    data: UserLoginRequest,
    db: AsyncSession,
) -> TokenResponse:
    logger.info(f"User login urinishi: phone={mask_phone(data.phone)}")

    # 1. Bloklangan?
    if await is_blocked(data.phone):
        raise BadRequestError(
            "Siz vaqtincha bloklangansiz. 15 daqiqadan keyin urinib ko'ring"
        )

    # 2. Userni topish
    result = await db.execute(
        select(User).where(
            User.phone == data.phone,
            User.is_deleted == False,
        )
    )
    user = result.scalar_one_or_none()

    # 3. User bormi + parol to'g'rimi?
    if not user or not verify_password(data.password, user.password_hash):
        attempts = await increment_attempts(data.phone)
        remaining = MAX_LOGIN_ATTEMPTS - attempts

        if attempts >= MAX_LOGIN_ATTEMPTS:
            await block_key(data.phone)
            raise BadRequestError(
                "Ko'p marta xato kiritdingiz. 15 daqiqaga bloklandi"
            )

        raise UnauthorizedError(
            f"Telefon yoki parol noto'g'ri. {remaining} ta urinish qoldi"
        )

    # 4. Akkaunt aktiv?
    if not user.is_active:
        logger.error(
            f"Login: bloklangan akkaunt: "
            f"id={user.id} "
            f"phone={mask_phone(user.phone)}"
        )
        raise UnauthorizedError("Akkaunt bloklangan. Adminga murojaat qiling")

    # 5. Muvaffaqiyatli login
    await reset_attempts(data.phone)
    user.update_last_login()

    logger.info(
        f"User login muvaffaqiyatli: "
        f"id={user.id} "
        f"phone={mask_phone(user.phone)}"
    )

    return TokenResponse(
        access_token=create_access_token({"sub": str(user.id), "role": "user"}),
        refresh_token=create_refresh_token({"sub": str(user.id), "role": "user"}),
    )


# ─────────────────────────────────────────
# SPECIALIST LOGIN
# ─────────────────────────────────────────

async def specialist_login(
    data: SpecialistLoginRequest,
    db: AsyncSession,
) -> TokenResponse:
    logger.info(f"Specialist login urinishi: username={data.username}")

    # 1. Bloklangan?
    if await is_blocked(data.username):
        raise BadRequestError(
            "Siz vaqtincha bloklangansiz. 15 daqiqadan keyin urinib ko'ring"
        )

    # 2. Specialistni topish
    result = await db.execute(
        select(Specialist).where(
            Specialist.username == data.username,
            Specialist.is_deleted == False,
        )
    )
    specialist = result.scalar_one_or_none()

    # 3. Specialist bormi + parol to'g'rimi?
    if not specialist or not verify_password(data.password, specialist.password_hash):
        attempts = await increment_attempts(data.username)
        remaining = MAX_LOGIN_ATTEMPTS - attempts

        if attempts >= MAX_LOGIN_ATTEMPTS:
            await block_key(data.username)
            raise BadRequestError(
                "Ko'p marta xato kiritdingiz. 15 daqiqaga bloklandi"
            )

        raise UnauthorizedError(
            f"Username yoki parol noto'g'ri. {remaining} ta urinish qoldi"
        )

    # 4. Akkaunt aktiv?
    if not specialist.is_active:
        logger.error(
            f"Specialist login: bloklangan: "
            f"id={specialist.id} "
            f"username={specialist.username}"
        )
        raise UnauthorizedError("Akkaunt bloklangan. Adminga murojaat qiling")

    # 5. Tasdiqlangan?
    if not specialist.is_verified:
        logger.warning(
            f"Specialist login: tasdiqlanmagan: "
            f"id={specialist.id} "
            f"username={specialist.username}"
        )
        raise UnauthorizedError("Akkaunt hali tasdiqlanmagan")

    # 6. Muvaffaqiyatli
    await reset_attempts(data.username)
    specialist.update_last_login()

    logger.info(
        f"Specialist login muvaffaqiyatli: "
        f"id={specialist.id} "
        f"username={specialist.username} "
        f"type={specialist.specialist_type.value}"
    )

    return TokenResponse(
        access_token=create_access_token({
            "sub": str(specialist.id),
            "role": specialist.specialist_type.value,
        }),
        refresh_token=create_refresh_token({
            "sub": str(specialist.id),
            "role": specialist.specialist_type.value,
        }),
    )


# ─────────────────────────────────────────
# REFRESH TOKEN
# ─────────────────────────────────────────

async def refresh_token(
    data: RefreshTokenRequest,
    db: AsyncSession,
) -> TokenResponse:
    logger.info("Refresh token so'rovi keldi")

    # 1. Tokenni decode qilish
    try:
        payload = decode_token(data.refresh_token)
    except ValueError:
        logger.warning("Refresh token: yaroqsiz token")
        raise UnauthorizedError("Refresh token yaroqsiz")

    # 2. Token type tekshirish
    if payload.get("type") != "refresh":
        logger.warning("Refresh token: noto'g'ri token turi")
        raise UnauthorizedError("Bu refresh token emas")

    user_id = payload.get("sub")
    role    = payload.get("role")

    if not user_id or not role:
        logger.error("Refresh token: to'liqsiz payload")
        raise UnauthorizedError("Token ma'lumotlari noto'g'ri")

    # 3. Role ga qarab tekshirish
    if role == "user":
        result = await db.execute(
            select(User).where(
                User.id == user_id,
                User.is_active == True,
                User.is_deleted == False,
            )
        )
        entity = result.scalar_one_or_none()
    else:
        result = await db.execute(
            select(Specialist).where(
                Specialist.id == user_id,
                Specialist.is_active == True,
                Specialist.is_deleted == False,
            )
        )
        entity = result.scalar_one_or_none()

    if not entity:
        logger.error(
            f"Refresh token: topilmadi: "
            f"id={user_id} role={role}"
        )
        raise UnauthorizedError("Foydalanuvchi topilmadi yoki bloklangan")

    logger.info(f"Token yangilandi: id={user_id} role={role}")

    return TokenResponse(
        access_token=create_access_token({"sub": user_id, "role": role}),
        refresh_token=create_refresh_token({"sub": user_id, "role": role}),
    )
