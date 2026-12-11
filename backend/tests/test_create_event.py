from datetime import datetime, timedelta, timezone

import pytest

from app.database import get_db
from app.main import app
from app.models import User

URL = "/api/events"
EVENT = {
    "code": "ROCK01",
    "name": "Rock Night",
    "venue": "City Hall",
    "category": "concert",
    "starts_at": (datetime.now(timezone.utc) + timedelta(days=30)).isoformat(),
    "price": 499,
    "seats_available": 100,
}


def auth_header(client, email, role="user"):
    """Register a user, optionally promote it in the test DB, and log in."""
    credentials = {"email": email, "password": "secret123"}
    client.post("/api/auth/register", json=credentials)
    for db in app.dependency_overrides[get_db]():
        db.query(User).filter(User.email == email).update({"role": role})
        db.commit()
    token = client.post("/api/auth/login", json=credentials).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin(client):
    return auth_header(client, "admin@example.com", role="admin")


def test_create_event_requires_token(client):
    assert client.post(URL, json=EVENT).status_code == 401


def test_normal_user_cannot_create_event(client):
    headers = auth_header(client, "user@example.com")

    assert client.post(URL, json=EVENT, headers=headers).status_code == 403


def test_admin_creates_event(client, admin):
    response = client.post(URL, json=EVENT, headers=admin)

    assert response.status_code == 201
    assert response.json()["id"]
    assert response.json()["code"] == EVENT["code"]


def test_duplicate_event_code_is_rejected(client, admin):
    client.post(URL, json=EVENT, headers=admin)

    assert client.post(URL, json=EVENT, headers=admin).status_code == 409


def test_negative_seats_are_rejected(client, admin):
    response = client.post(URL, json={**EVENT, "seats_available": -1}, headers=admin)

    assert response.status_code == 422
