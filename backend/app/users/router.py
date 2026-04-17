# backend/app/users/router.py

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import CurrentUser
from app.users import service
from app.users.schemas import (
    ChangePasswordRequest,
    UserResponse,
    UserUpdateRequest,
)

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


# ─────────────────────────────────────────
# PROFIL KO'RISH
# ─────────────────────────────────────────

@router.get(
    "/me",
    response_model=UserResponse,
    status_code=200,
    summary="O'z profilini ko'rish",
)
async def get_profile(
    current_user: CurrentUser,
) -> UserResponse:
    return await service.get_profile(current_user=current_user)


# ─────────────────────────────────────────
# PROFIL TAHRIRLASH
# ─────────────────────────────────────────

@router.patch(
    "/me",
    response_model=UserResponse,
    status_code=200,
    summary="Profilni tahrirlash",
)
async def update_profile(
    data: UserUpdateRequest,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> UserResponse:
    return await service.update_profile(
        current_user=current_user,
        data=data,
        db=db,
    )


# ─────────────────────────────────────────
# PAROL O'ZGARTIRISH
# ─────────────────────────────────────────

@router.patch(
    "/me/password",
    status_code=200,
    summary="Parol o'zgartirish",
)
async def change_password(
    data: ChangePasswordRequest,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
) -> dict:
    return await service.change_password(
        current_user=current_user,
        data=data,
        db=db,
    )


# ─────────────────────────────────────────
# AKKAUNT O'CHIRISH
# ─────────────────────────────────────────
#
# @router.delete(
#     "/me",
#     status_code=200,
#     summary="Akkauntni o'chirish",
# )
# async def delete_account(
#     current_user: CurrentUser,
#     db: AsyncSession = Depends(get_db),
# ) -> dict:
#     from pydantic import BaseModel
#
#     class DeleteRequest(BaseModel):
#         password: str
#
#     from fastapi import Body
#     password: str = Body(..., embed=True)
#
#     return await service.delete_account(
#         current_user=current_user,
#         password=password,
#         db=db,
#     )
