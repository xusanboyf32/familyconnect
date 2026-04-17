# backend/tests/conftest.py

import asyncio
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from faker import Faker
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings
from app.core.database import Base, get_db
from main import app

fake = Faker()

# --- Test database ---
TEST_DATABASE_URL = settings.DATABASE_URL.replace(
    "/familyconnectdb", "/familyconnect_test"
)

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
)

TestSessionLocal = async_sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


# --- Jadvallar ---
@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_database():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


# --- Session ---
@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with TestSessionLocal() as session:
        yield session
        await session.rollback()


# --- DB override ---
async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
    async with TestSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


app.dependency_overrides[get_db] = override_get_db


# --- Client ---
@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


# --- Fake user data generator ---
def make_user_data() -> dict:
    return {
        "first_name": fake.first_name(),
        "last_name": fake.last_name(),
        "email": fake.unique.email(),
        "phone": "+998" + str(fake.random_int(min=900000000, max=999999999)),
        "password": "TestPass123!@#",
    }


# --- Registered user fixture ---
@pytest_asyncio.fixture
async def registered_user(client: AsyncClient) -> dict:
    data = make_user_data()
    response = await client.post("/api/v1/auth/register", json=data)
    assert response.status_code == 201
    result = response.json()
    return {
        "data": result,
        "access_token": result["tokens"]["access_token"],
        "refresh_token": result["tokens"]["refresh_token"],
        "phone": data["phone"],
        "password": data["password"],
        "email": data["email"],
    }


# --- Auth headers ---
@pytest_asyncio.fixture
async def auth_headers(registered_user: dict) -> dict:
    return {"Authorization": f"Bearer {registered_user['access_token']}"}


# --- Invalid token headers ---
@pytest_asyncio.fixture
def invalid_token_headers() -> dict:
    return {"Authorization": "Bearer invalid.token.here"}


# --- Expired token headers ---
@pytest_asyncio.fixture
def expired_token_headers() -> dict:
    expired = (
        "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9."
        "eyJzdWIiOiIxMjM0NTY3ODkwIiwicm9sZSI6InVzZXIiLCJleHAiOjE2MDAwMDAwMDB9."
        "invalid_signature"
    )
    return {"Authorization": f"Bearer {expired}"}
