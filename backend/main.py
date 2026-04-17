# backend/main.py

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.core.config import settings
from app.core.logging import logger
from app.core.middleware import LoggingMiddleware
from app.core.rate_limit import limiter

from app.auth.router import router as auth_router
from app.users.router import router as users_router
from app.specialists.router import router as specialists_router
from app.articles.router import router as articles_router
from app.books.router import router as books_router
from app.bookings.router import router as bookings_router


# ─────────────────────────────────────────
# LIFESPAN
# ─────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(
        f"{settings.APP_NAME} ishga tushdi | "
        f"env={settings.APP_ENV} | "
        f"debug={settings.DEBUG}"
    )
    yield
    logger.info(f"{settings.APP_NAME} to'xtatildi")


# ─────────────────────────────────────────
# APP
# ─────────────────────────────────────────

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    debug=settings.DEBUG,
    docs_url="/docs" if not settings.is_production else None,
    redoc_url="/redoc" if not settings.is_production else None,
    lifespan=lifespan,
)


# ─────────────────────────────────────────
# RATE LIMITER
# ─────────────────────────────────────────

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)


# ─────────────────────────────────────────
# MIDDLEWARE
# ─────────────────────────────────────────

app.add_middleware(LoggingMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────
# ROUTERS
# ─────────────────────────────────────────

app.include_router(auth_router,        prefix=settings.API_V1_PREFIX)
app.include_router(users_router,       prefix=settings.API_V1_PREFIX)
app.include_router(specialists_router, prefix=settings.API_V1_PREFIX)
app.include_router(articles_router,    prefix=settings.API_V1_PREFIX)
app.include_router(books_router,       prefix=settings.API_V1_PREFIX)
app.include_router(bookings_router,    prefix=settings.API_V1_PREFIX)


# ─────────────────────────────────────────
# HEALTH CHECK
# ─────────────────────────────────────────

@app.get("/health", tags=["Health"])
async def health_check() -> dict:
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "env": settings.APP_ENV,
    }
