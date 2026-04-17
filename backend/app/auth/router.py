# backend/app/auth/router.py

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.rate_limit import AUTH_LIMIT, limiter
from app.auth import service
from app.auth.schemas import (
    RefreshTokenRequest,
    SpecialistLoginRequest,
    TokenResponse,
    UserLoginRequest,
    UserRegisterRequest,
)

router = APIRouter(
    prefix="/auth",
    tags=["Auth"],
)


# ─────────────────────────────────────────
# USER REGISTER
# ─────────────────────────────────────────

@router.post(
    "/register",
    response_model=None,
    status_code=201,
    summary="User ro'yxatdan o'tish",
)
@limiter.limit(AUTH_LIMIT)
async def register(
    request: Request,
    data: UserRegisterRequest,
    db: AsyncSession = Depends(get_db),
) -> dict:
    return await service.register(data=data, db=db)


# ─────────────────────────────────────────
# USER LOGIN
# ─────────────────────────────────────────

@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=200,
    summary="User login",
)
@limiter.limit(AUTH_LIMIT)
async def login(
    request: Request,
    data: UserLoginRequest,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    return await service.login(data=data, db=db)


# ─────────────────────────────────────────
# SPECIALIST LOGIN
# ─────────────────────────────────────────

@router.post(
    "/specialist/login",
    response_model=TokenResponse,
    status_code=200,
    summary="Specialist login",
)
@limiter.limit(AUTH_LIMIT)
async def specialist_login(
    request: Request,
    data: SpecialistLoginRequest,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    return await service.specialist_login(data=data, db=db)


# ─────────────────────────────────────────
# REFRESH TOKEN
# ─────────────────────────────────────────

@router.post(
    "/refresh",
    response_model=TokenResponse,
    status_code=200,
    summary="Token yangilash",
)
async def refresh_token(
    data: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    return await service.refresh_token(data=data, db=db)
