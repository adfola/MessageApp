import pytest
from fastapi.testclient import TestClient

from app.core.cache import cache_service
from app.core.middleware import should_skip_auth
from main import app


@pytest.mark.asyncio
async def test_cache_round_trip_and_invalidation():
    key = "test:cache:roundtrip"
    await cache_service.delete(key)

    await cache_service.set(key, {"message": "ok"}, ttl=30)
    cached = await cache_service.get(key)

    assert cached == {"message": "ok"}

    invalidated = await cache_service.delete(key)
    assert invalidated is True
    assert await cache_service.get(key) is None


def test_public_routes_are_not_protected_by_auth_middleware():
    assert should_skip_auth("/health") is True
    assert should_skip_auth("/api/v1/auth/login") is True
    assert should_skip_auth("/api/v1/users/search") is False


from unittest.mock import patch, AsyncMock

@patch("main.check_database_connection", new_callable=AsyncMock)
@patch("main.check_redis_connection", new_callable=AsyncMock)
def test_health_endpoint_reports_database_and_redis_status(mock_redis_conn, mock_db_conn):
    mock_db_conn.return_value = True
    mock_redis_conn.return_value = True

    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert "database" in payload
    assert "redis" in payload
    assert payload["database"]["connected"] is True
    assert payload["redis"]["connected"] is True
