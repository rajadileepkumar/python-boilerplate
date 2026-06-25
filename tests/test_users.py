import pytest

USER_PAYLOAD = {"name": "Test User", "email": "test@example.com", "password": "secret123"}

@pytest.mark.asyncio
async def test_create_user(client):
    r = await client.post("/api/v1/users", json=USER_PAYLOAD)
    assert r.status_code == 201
    data = r.json()
    assert data["data"]["email"] == USER_PAYLOAD["email"]
    assert data["data"]["name"] == USER_PAYLOAD["name"]
    assert "id" in data["data"]

@pytest.mark.asyncio
async def test_create_duplicate_user(client):
    await client.post("/api/v1/users", json=USER_PAYLOAD)
    r = await client.post("/api/v1/users", json=USER_PAYLOAD)
    assert r.status_code == 409

@pytest.mark.asyncio
async def test_list_users(client):
    r = await client.get("/api/v1/users")
    assert r.status_code == 200
    body = r.json()
    assert "items" in body
    assert "total" in body

@pytest.mark.asyncio
async def test_get_user(client):
    create = await client.post("/api/v1/users", json={**USER_PAYLOAD, "email": "get@example.com"})
    user_id = create.json()["data"]["id"]
    r = await client.get(f"/api/v1/users/{user_id}")
    assert r.status_code == 200
    assert r.json()["data"]["id"] == user_id

@pytest.mark.asyncio
async def test_update_user(client):
    create = await client.post("/api/v1/users", json={**USER_PAYLOAD, "email": "update@example.com"})
    user_id = create.json()["data"]["id"]
    r = await client.patch(f"/api/v1/users/{user_id}", json={"name": "Updated Name"})
    assert r.status_code == 200
    assert r.json()["data"]["name"] == "Updated Name"

@pytest.mark.asyncio
async def test_delete_user(client):
    create = await client.post("/api/v1/users", json={**USER_PAYLOAD, "email": "del@example.com"})
    user_id = create.json()["data"]["id"]
    r = await client.delete(f"/api/v1/users/{user_id}")
    assert r.status_code == 200
    gone = await client.get(f"/api/v1/users/{user_id}")
    assert gone.status_code == 404

@pytest.mark.asyncio
async def test_get_nonexistent_user(client):
    r = await client.get("/api/v1/users/does-not-exist")
    assert r.status_code == 404
