import pytest

@pytest.mark.asyncio
async def test_health(client):
    r = await client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.json()["status"] == "healthy"

@pytest.mark.asyncio
async def test_readiness(client):
    r = await client.get("/api/v1/health/ready")
    assert r.status_code == 200
