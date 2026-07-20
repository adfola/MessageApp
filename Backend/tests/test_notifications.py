from types import SimpleNamespace
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.api import deps
from main import app


@pytest.fixture
def client():
    app.router.on_startup.clear()
    app.router.on_shutdown.clear()

    async def override_get_current_user():
        return SimpleNamespace(
            id=UUID("11111111-1111-1111-1111-111111111111"),
            username="tester",
            email="tester@example.com",
            display_name="Tester",
            bio="Hello",
            avatar_url=None,
            is_active=True,
            last_seen=None,
        )

    app.dependency_overrides[deps.get_current_user] = override_get_current_user
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_notifications_flow(client):
    # 1. Get notifications list
    response = client.get("/api/v1/notifications/")
    assert response.status_code == 200
    payload = response.json()
    assert "total" in payload
    assert "unread_count" in payload
    assert "items" in payload
    assert isinstance(payload["items"], list)

    # 2. Mark all read
    mark_all_response = client.post("/api/v1/notifications/mark-all-read")
    assert mark_all_response.status_code == 200
    assert mark_all_response.json() == {"message": "All notifications marked as read"}

    # 3. Get notification preferences
    prefs_response = client.get("/api/v1/notifications/preferences")
    assert prefs_response.status_code == 200
    prefs = prefs_response.json()
    assert "friend_requests" in prefs
    assert "new_messages" in prefs

    # 4. Update preferences
    update_response = client.put(
        "/api/v1/notifications/preferences",
        json={
            "friend_requests": False,
            "friend_requests_accepted": True,
            "new_messages": True,
            "user_online_offline": True,
            "push_notifications": True,
            "email_notifications": False,
            "quiet_hours_enabled": False,
        }
    )
    assert update_response.status_code == 200
    updated_prefs = update_response.json()
    assert updated_prefs["friend_requests"] is False
    assert updated_prefs["email_notifications"] is False
