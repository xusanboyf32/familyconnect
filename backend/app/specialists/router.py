# backend/app/specialists/router.py

from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import CurrentAdmin, CurrentSpecialist
from app.specialists import service
from app.specialists.enums import SpecialistType
from app.specialists.schemas import (
    SpecialistChangePasswordRequest,
    SpecialistListResponse,
    SpecialistPrivateResponse,
    SpecialistPublicResponse,
    SpecialistUpdateRequest,
)

router = APIRouter(
    prefix="/specialists",
    tags=["Specialists"],
)


# ─────────────────────────────────────────
# OCHIQ (login shart emas)
# ─────────────────────────────────────────

@router.get(
    "/",
    response_model=SpecialistListResponse,
    status_code=200,
    summary="Barcha mutaxassislar ro'yxati",
)
async def get_all_specialists(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
) -> SpecialistListResponse:
    return await service.get_all_specialists(
        db=db,
        page=page,
        limit=limit,
    )


@router.get(
    "/type/{specialist_type}",
    response_model=SpecialistListResponse,
    status_code=200,
    summary="Tur bo'yicha mutaxassislar",
)
async def get_by_type(
    specialist_type: SpecialistType,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
) -> SpecialistListResponse:
    return await service.get_by_type(
        specialist_type=specialist_type,
        db=db,
        page=page,
        limit=limit,
    )


@router.get(
    "/{specialist_id}",
    response_model=SpecialistPublicResponse,
    status_code=200,
    summary="Bitta mutaxassis profili",
)
async def get_specialist(
    specialist_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> SpecialistPublicResponse:
    return await service.get_specialist(
        specialist_id=specialist_id,
        db=db,
    )


# ─────────────────────────────────────────
# SPECIALIST (login kerak)
# ─────────────────────────────────────────

@router.get(
    "/me",
    response_model=SpecialistPrivateResponse,
    status_code=200,
    summary="O'z profilini ko'rish",
)
async def get_my_profile(
    current_specialist: CurrentSpecialist,
) -> SpecialistPrivateResponse:
    return await service.get_my_profile(
        current_specialist=current_specialist,
    )


@router.patch(
    "/me",
    response_model=SpecialistPrivateResponse,
    status_code=200,
    summary="O'z profilini tahrirlash",
)
async def update_profile(
    data: SpecialistUpdateRequest,
    current_specialist: CurrentSpecialist,
    db: AsyncSession = Depends(get_db),
) -> SpecialistPrivateResponse:
    return await service.update_profile(
        current_specialist=current_specialist,
        data=data,
        db=db,
    )


@router.patch(
    "/me/password",
    status_code=200,
    summary="Parol o'zgartirish",
)
async def change_password(
    data: SpecialistChangePasswordRequest,
    current_specialist: CurrentSpecialist,
    db: AsyncSession = Depends(get_db),
) -> dict:
    return await service.change_password(
        current_specialist=current_specialist,
        data=data,
        db=db,
    )


# ─────────────────────────────────────────
# ADMIN (faqat admin)
# ─────────────────────────────────────────

@router.patch(
    "/{specialist_id}/verify",
    response_model=SpecialistPublicResponse,
    status_code=200,
    summary="Mutaxassisni tasdiqlash",
)
async def verify_specialist(
    specialist_id: UUID,
    current_admin: CurrentAdmin,
    db: AsyncSession = Depends(get_db),
) -> SpecialistPublicResponse:
    return await service.verify_specialist(
        specialist_id=specialist_id,
        db=db,
    )
