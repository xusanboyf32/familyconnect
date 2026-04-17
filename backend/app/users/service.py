# backend/app/users/service.py

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BadRequestError, ForbiddenError, NotFoundError
from app.core.logging import logger, mask_phone
from app.core.security import hash_password, verify_password
from app.users import repository as user_repo
from app.users.models import User
from app.users.schemas import (
    ChangePasswordRequest,
    UserResponse,
    UserUpdateRequest,
)


# ─────────────────────────────────────────
# PROFIL KO'RISH
# ─────────────────────────────────────────

async def get_profile(
    current_user: User,
) -> UserResponse:
    logger.info(f"Profil ko'rildi: id={current_user.id}")
    return UserResponse.model_validate(current_user)


# ─────────────────────────────────────────
# PROFIL TAHRIRLASH
# ─────────────────────────────────────────

async def update_profile(
    current_user: User,
    data: UserUpdateRequest,
    db: AsyncSession,
) -> UserResponse:

    # Yuborilgan ma'lumot bormi?
    if not data.model_dump(exclude_none=True):
        raise BadRequestError("O'zgartirish uchun ma'lumot yuboring")

    updated_user = await user_repo.update_profile(
        user=current_user,
        data=data,
        db=db,
    )

    logger.info(f"Profil yangilandi: id={current_user.id}")

    return UserResponse.model_validate(updated_user)


# ─────────────────────────────────────────
# PAROL O'ZGARTIRISH
# ─────────────────────────────────────────

async def change_password(
    current_user: User,
    data: ChangePasswordRequest,
    db: AsyncSession,
) -> dict:

    # 1. Eski parol to'g'rimi?
    if not verify_password(data.old_password, current_user.password_hash):
        logger.warning(
            f"Parol o'zgartirish: xato parol: "
            f"id={current_user.id} "
            f"phone={mask_phone(current_user.phone)}"
        )
        raise BadRequestError("Eski parol noto'g'ri")

    # 2. Yangi parol eski parol bilan bir xilmi?
    if verify_password(data.new_password, current_user.password_hash):
        raise BadRequestError("Yangi parol eski parol bilan bir xil bo'lmasin")

    # 3. Yangi parolni hash qilib saqlash
    await user_repo.update_password(
        user=current_user,
        new_password_hash=hash_password(data.new_password),
        db=db,
    )

    logger.info(
        f"Parol muvaffaqiyatli o'zgartirildi: "
        f"id={current_user.id} "
        f"phone={mask_phone(current_user.phone)}"
    )

    return {"message": "Parol muvaffaqiyatli o'zgartirildi"}


# ─────────────────────────────────────────
# AKKAUNT O'CHIRISH
# ─────────────────────────────────────────

async def delete_account(
    current_user: User,
    password: str,
    db: AsyncSession,
) -> dict:

    # 1. Parol tasdiq
    if not verify_password(password, current_user.password_hash):
        logger.warning(
            f"Akkaunt o'chirish: xato parol: "
            f"id={current_user.id} "
            f"phone={mask_phone(current_user.phone)}"
        )
        raise BadRequestError("Parol noto'g'ri")

    # 2. Soft delete
    await user_repo.soft_delete(
        user=current_user,
        db=db,
    )

    logger.info(
        f"Akkaunt o'chirildi: "
        f"id={current_user.id} "
        f"phone={mask_phone(current_user.phone)}"
    )

    return {"message": "Akkaunt muvaffaqiyatli o'chirildi"}

