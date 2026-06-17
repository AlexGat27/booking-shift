import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.auth import create_access_token, decode_token, hash_password, verify_password
from app.database import Base, get_db
from app.main import app
from app.models import Booking, Room, TimeSlot, User, UserRole
from app.seed import USERS, seed_data

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"


def user_password(login: str) -> str:
    return next(password for l, password, _ in USERS if l == login)


@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine(TEST_DB_URL)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        await seed_data(session)
        yield session

    await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def auth_headers(client):
    response = await client.post(
        "/auth/login", json={"login": "ivan", "password": user_password("ivan")}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def admin_headers(client):
    response = await client.post(
        "/auth/login", json={"login": "admin", "password": user_password("admin")}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
