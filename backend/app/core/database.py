# backend/app/core/database.py

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import MetaData

from app.core.config import settings


# --- Naming convention ---
# Index, constraint larni avtomatik nomlash uchun xolos indexlash emas bu
# Migration da chalkashlik bo'lmaydi
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",  # index
    "uq": "uq_%(table_name)s_%(column_0_name)s", # unique
    "ck": "ck_%(table_name)s_%(constraint_name)s", #
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",  # foreign key
    "pk": "pk_%(table_name)s", # primmary key
}


# --- Engine ---
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,           # DEBUG=True bo'lsa SQL loglar ko'rinadi
    pool_size=20,                   # doimiy ochiq ulanishlar soni
    max_overflow=40,               # qo'shimcha ulanishlar (yuklama ko'p bo'lsa)
    pool_pre_ping=True,            # ulanish o'lik bo'lsa avtomatik yangilaydi
    pool_recycle=3600,             # 1 soatda ulanishni yangilaydi
)


# --- Session ---
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,        # commit dan keyin objectlar o'chib ketmaydi
    autocommit=False,
    autoflush=False,
)


# --- Base model ---
class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)


# --- Dependency ---
async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise

