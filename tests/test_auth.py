import pytest

@pytest.mark.asyncio
async def test_login_success(client):
    await client.post("/api/v1/users", json={"name": "Auth User", "email": "auth@example.com", "password": "secret123"})
    r = await client.post("/api/v1/auth/login", json={"email": "auth@example.com", "password": "secret123"})
    assert r.status_code == 200
    data = r.json()
    assert "access_token" in data
    assert "refresh_token" in data

@pytest.mark.asyncio
async def test_login_bad_password(client):
    await client.post("/api/v1/users", json={"name": "Auth2", "email": "auth2@example.com", "password": "secret123"})
    r = await client.post("/api/v1/auth/login", json={"email": "auth2@example.com", "password": "wrongpass"})
    assert r.status_code == 401

@pytest.mark.asyncio
async def test_login_unknown_user(client):
    r = await client.post("/api/v1/auth/login", json={"email": "ghost@example.com", "password": "whatever"})
    assert r.status_code == 401
