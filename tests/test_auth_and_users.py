import pytest
from httpx import AsyncClient

from src.core.config import settings
from tests.conftest import get_auth_headers


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient) -> None:
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_login_superadmin_and_invalid_credentials(client: AsyncClient) -> None:
    resp = await client.post(
        "/login/access-token",
        data={
            "username": settings.FIRST_SUPERADMIN,
            "password": settings.FIRST_SUPERADMIN_PASSWORD,
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert isinstance(body["access_token"], str) and body["access_token"]

    bad_resp = await client.post(
        "/login/access-token",
        data={
            "username": settings.FIRST_SUPERADMIN,
            "password": "wrong-password",
        },
    )
    assert bad_resp.status_code == 400


@pytest.mark.asyncio
async def test_users_crud_and_role_permissions(client: AsyncClient) -> None:
    superadmin_headers = await get_auth_headers(client)

    # Get current superadmin profile
    me_resp = await client.get("/users/me", headers=superadmin_headers)
    assert me_resp.status_code == 200
    me_data = me_resp.json()
    assert me_data["email"] == settings.FIRST_SUPERADMIN
    assert me_data["role"] == "super_admin"

    # Superadmin creates a regular user
    user_resp = await client.post(
        "/users",
        headers=superadmin_headers,
        json={
            "email": "reporter@example.com",
            "password": "password123",
            "first_name": "Ali",
            "last_name": "Rezaei",
            "role": "user",
        },
    )
    assert user_resp.status_code == 201, user_resp.text
    created_user = user_resp.json()
    assert created_user["full_name"] == "Ali Rezaei"
    assert created_user["role"] == "user"

    # Removed 'admin' role is rejected by schema validation
    invalid_role_resp = await client.post(
        "/users",
        headers=superadmin_headers,
        json={
            "email": "removed-admin@example.com",
            "password": "password123",
            "role": "admin",
        },
    )
    assert invalid_role_resp.status_code == 422

    # Duplicate email rejected
    dup_resp = await client.post(
        "/users",
        headers=superadmin_headers,
        json={
            "email": "reporter@example.com",
            "password": "password123",
            "role": "user",
        },
    )
    assert dup_resp.status_code == 400

    # Superadmin cannot create another super_admin
    forbidden_sa_resp = await client.post(
        "/users",
        headers=superadmin_headers,
        json={
            "email": "other-sa@example.com",
            "password": "password123",
            "role": "super_admin",
        },
    )
    assert forbidden_sa_resp.status_code == 403

    # Regular user logs in, reads/updates /users/me, but cannot list all users
    user_headers = await get_auth_headers(
        client, email="reporter@example.com", password="password123"
    )
    assert (await client.get("/users", headers=user_headers)).status_code == 403

    update_me_resp = await client.put(
        "/users/me",
        headers=user_headers,
        json={"first_name": "Sara"},
    )
    assert update_me_resp.status_code == 200
    assert update_me_resp.json()["full_name"] == "Sara Rezaei"

    # List users as superadmin (returns a plain list)
    list_resp = await client.get("/users", headers=superadmin_headers)
    assert list_resp.status_code == 200
    listed = list_resp.json()
    assert isinstance(listed, list)
    assert len(listed) == 2

    # Update user as superadmin (deactivate), verify login rejected for inactive user
    upd_resp = await client.put(
        f"/users/{created_user['id']}",
        headers=superadmin_headers,
        json={"is_active": False},
    )
    assert upd_resp.status_code == 200
    assert upd_resp.json()["is_active"] is False

    inactive_login = await client.post(
        "/login/access-token",
        data={"username": "reporter@example.com", "password": "password123"},
    )
    assert inactive_login.status_code == 400

    # Superadmin cannot delete themselves
    self_del_resp = await client.delete(
        f"/users/{me_data['id']}", headers=superadmin_headers
    )
    assert self_del_resp.status_code == 403

    # Delete user as superadmin
    del_resp = await client.delete(
        f"/users/{created_user['id']}", headers=superadmin_headers
    )
    assert del_resp.status_code == 200
    assert (
        await client.get(f"/users/{created_user['id']}", headers=superadmin_headers)
    ).status_code == 404


@pytest.mark.asyncio
async def test_invalid_jwt_rejected(client: AsyncClient) -> None:
    resp = await client.get(
        "/users/me", headers={"Authorization": "Bearer invalid.jwt.token"}
    )
    assert resp.status_code == 401
    assert resp.headers.get("www-authenticate") == "Bearer"
