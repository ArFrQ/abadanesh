from collections.abc import AsyncGenerator
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.config import settings
from src.database import Base
from src.dependencies import get_db
from src.initial_data import init_db
from src.main import app


@pytest.fixture
async def client(tmp_path: Path) -> AsyncGenerator[AsyncClient]:
    db_path = tmp_path / "test.db"
    test_engine = create_async_engine(f"sqlite+aiosqlite:///{db_path}")
    test_session_maker = async_sessionmaker(
        bind=test_engine,
        autoflush=False,
        expire_on_commit=False,
    )

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with test_session_maker() as session:
        await init_db(db=session)

    async def override_get_db() -> AsyncGenerator[AsyncSession]:
        async with test_session_maker() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            yield ac
    finally:
        app.dependency_overrides.clear()
        await test_engine.dispose()


async def get_auth_headers(
    client: AsyncClient,
    email: str | None = None,
    password: str | None = None,
) -> dict[str, str]:
    resp = await client.post(
        "/login/access-token",
        data={
            "username": email or settings.FIRST_SUPERADMIN,
            "password": password or settings.FIRST_SUPERADMIN_PASSWORD,
        },
    )
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
