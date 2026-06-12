"""
ProposalFlow AI — Test Configuration
Provides async test fixtures for database, API client, and mock services.
"""

import asyncio
from typing import AsyncGenerator, Generator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import Settings
from app.database import get_db
from app.models.base import Base


# ---- Test Settings Override ----
def get_test_settings() -> Settings:
    """Return settings with test database URL (SQLite async for testing)."""
    return Settings(
        DATABASE_URL="sqlite+aiosqlite:///./test.db",
        GOOGLE_API_KEY="test-api-key",
        SECRET_KEY="test-secret-key",
        ENVIRONMENT="testing",
        FAISS_INDEX_PATH="./test_data/faiss_index",
        UPLOAD_DIR="./test_data/uploads",
        GENERATED_DIR="./test_data/generated",
    )


# ---- Test Database Engine ----
test_engine = create_async_engine(
    "sqlite+aiosqlite:///./test.db",
    echo=False,
)

TestSessionLocal = async_sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Create an event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Create tables, yield a session, then drop tables."""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with TestSessionLocal() as session:
        yield session

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(scope="function")
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Create an async HTTP test client with DB dependency override."""
    from app.main import app

    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()
