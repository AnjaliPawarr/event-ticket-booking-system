from datetime import datetime

from tests.test_booking import book, create_event
from tests.test_create_event import EVENT, auth_header

# bcrypt accepts at most 72 bytes
LONG_PASSWORD = "a" * 73


def test_my_bookings_shows_event_name_and_time(client):
    admin = auth_header(client, "admin@example.com", role="admin")
    user = auth_header(client, "user@example.com")
    event = create_event(client, admin)
    book(client, user, event["id"], 1)

    booking = client.get("/api/bookings/me", headers=user).json()[0]

    assert booking["event_name"] == EVENT["name"]
    assert datetime.fromisoformat(booking["event_starts_at"]) == datetime.fromisoformat(
        EVENT["starts_at"]
    )


def test_register_rejects_too_long_password(client):
    credentials = {"email": "anu@example.com", "password": LONG_PASSWORD}

    assert client.post("/api/auth/register", json=credentials).status_code == 422


def test_login_with_too_long_password_is_just_invalid(client):
    credentials = {"email": "anu@example.com", "password": LONG_PASSWORD}

    assert client.post("/api/auth/login", json=credentials).status_code == 401
