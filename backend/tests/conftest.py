"""
Shared pytest fixtures.

Strategy:
- Session-scoped engine: create all tables once per test run.
- Function-scoped clean_db: truncate via a dedicated raw asyncpg connection
  AFTER the test session is fully closed — avoids pool/operation conflicts.
- Each test gets an isolated HTTP client via httpx.ASGITransport.
"""

import asyncio
from typing import AsyncGenerator

import asyncpg
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.database import Base, get_db
from app.main import app

# ── Test database config ──────────────────────────────────────────────────────
TEST_DB_URL_SA = (
    "postgresql+asyncpg://job_recommender_user:yourAppPassword123"
    "@localhost:5432/job_recommender_test"
)
TEST_DB_URL_PG = (
    "postgresql://job_recommender_user:yourAppPassword123"
    "@localhost:5432/job_recommender_test"
)

test_engine = create_async_engine(TEST_DB_URL_SA, echo=False, pool_size=5)

TestSessionLocal = async_sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)


# ── Override get_db → use test session ───────────────────────────────────────
async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
    async with TestSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


app.dependency_overrides[get_db] = override_get_db


# ── Session-scoped: create tables once ───────────────────────────────────────
@pytest_asyncio.fixture(scope="session", autouse=True)
async def create_tables():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await test_engine.dispose()


# ── Function-scoped: raw asyncpg TRUNCATE after every test ───────────────────
@pytest_asyncio.fixture(autouse=True)
async def clean_db():
    """
    Uses a dedicated raw asyncpg connection (not from the SA pool) to TRUNCATE
    all tables after each test. RESTART IDENTITY resets auto-increment counters.
    CASCADE handles FK dependencies automatically.
    """
    global test_engine
    yield
    # Dispose SA pool first to release any lingering connections
    await test_engine.dispose()

    conn = await asyncpg.connect(TEST_DB_URL_PG)
    try:
        table_names = [f'"{t.name}"' for t in reversed(Base.metadata.sorted_tables)]
        if table_names:
            await conn.execute(
                f"TRUNCATE TABLE {', '.join(table_names)} RESTART IDENTITY CASCADE"
            )
    finally:
        await conn.close()

    # Recreate pool for next test
    test_engine = create_async_engine(TEST_DB_URL_SA, echo=False, pool_size=5)
    TestSessionLocal.configure(bind=test_engine)


# ── HTTP client ───────────────────────────────────────────────────────────────
@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac


# ── Helper: register + login helpers ─────────────────────────────────────────
async def _register_and_login(
    client: AsyncClient, email: str, password: str, role: str
) -> dict:
    await client.post(
        "/api/users/register",
        json={
            "email": email,
            "password": password,
            "role": role,
        },
    )
    resp = await client.post(
        "/api/users/login",
        json={
            "email": email,
            "password": password,
        },
    )
    return resp.json()


@pytest_asyncio.fixture
async def admin_token(client: AsyncClient) -> str:
    data = await _register_and_login(client, "admin@test.com", "admin1234", "admin_bkk")
    return data["access_token"]


@pytest_asyncio.fixture
async def alumni_token(client: AsyncClient) -> str:
    data = await _register_and_login(client, "alumni@test.com", "alumni1234", "alumni")
    return data["access_token"]


@pytest_asyncio.fixture
async def admin_user(client: AsyncClient) -> dict:
    return await _register_and_login(client, "admin@test.com", "admin1234", "admin_bkk")


@pytest_asyncio.fixture
async def alumni_user(client: AsyncClient) -> dict:
    return await _register_and_login(client, "alumni@test.com", "alumni1234", "alumni")


@pytest_asyncio.fixture
async def sample_jobs(client: AsyncClient, admin_token: str) -> list[dict]:
    jobs_data = [
        {
            "title": "Python Backend Engineer",
            "company": "TechCorp",
            "skills_required": "Python FastAPI PostgreSQL Docker REST API",
            "location": "Jakarta",
        },
        {
            "title": "Data Scientist",
            "company": "DataLab",
            "skills_required": "Python Machine Learning scikit-learn Pandas NumPy Statistics",
            "location": "Bandung",
        },
        {
            "title": "Frontend Developer",
            "company": "WebCo",
            "skills_required": "JavaScript React TypeScript CSS HTML Vue",
            "location": "Surabaya",
        },
        {
            "title": "ML Engineer",
            "company": "AIStartup",
            "skills_required": "Python TensorFlow scikit-learn Deep Learning MLOps Kubernetes",
            "location": "Jakarta",
        },
    ]
    results = []
    for job in jobs_data:
        resp = await client.post(
            "/api/jobs",
            json=job,
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        results.append(resp.json())
    return results
