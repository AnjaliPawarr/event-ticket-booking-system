from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import pytest

from tests.test_create_event import EVENT, auth_header


@pytest.fixture
def admin(client):
    return auth_header(client, "admin@example.com", role="admin")


@pytest.fixture
def user(client):
    return auth_header(client, "user@example.com")


def create_event(client, admin, **changes):
    return client.post("/api/events", json={**EVENT, **changes}, headers=admin).json()


def book(client, headers, event_id, tickets):
    return client.post(f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers)


def seats_left(client, headers):
    return client.get("/api/events", headers=headers).json()[0]["seats_available"]


def test_booking_stores_record_and_reduces_seats(client, admin, user):
    event = create_event(client, admin)

    response = book(client, user, event["id"], 2)

    assert response.status_code == 201
    booking = response.json()
    assert booking["event_id"] == event["id"]
    assert booking["tickets"] == 2
    assert booking["total_price"] == 998
    assert booking["status"] == "confirmed"
    assert booking["booked_at"]
    assert seats_left(client, user) == 98


@pytest.mark.parametrize("tickets, status", [(0, 422), (-1, 422), (1.5, 422), ("2", 422), (101, 409)])
def test_invalid_ticket_count_changes_nothing(client, admin, user, tickets, status):
    event = create_event(client, admin)

    assert book(client, user, event["id"], tickets).status_code == status
    assert seats_left(client, user) == 100


def test_past_event_cannot_be_booked(client, admin, user):
    yesterday = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
    event = create_event(client, admin, starts_at=yesterday)

    assert book(client, user, event["id"], 1).status_code == 400


def test_parallel_requests_cannot_overbook(client, admin, user):
    event = create_event(client, admin, seats_available=1)

    with ThreadPoolExecutor(max_workers=5) as pool:
        results = pool.map(lambda _: book(client, user, event["id"], 1).status_code, range(5))

    assert sorted(results) == [201, 409, 409, 409, 409]


def test_my_bookings_keeps_old_price_and_hides_other_users(client, admin, user):
    event = create_event(client, admin)
    book(client, user, event["id"], 1)
    client.put(f"/api/events/{event['id']}", json={**EVENT, "price": 999}, headers=admin)
    other = auth_header(client, "other@example.com")

    mine = client.get("/api/bookings/me", headers=user).json()

    assert [b["total_price"] for b in mine] == [499]
    assert client.get("/api/bookings/me", headers=other).json() == []


def test_event_with_bookings_cannot_be_deleted(client, admin, user):
    event = create_event(client, admin)
    book(client, user, event["id"], 1)

    assert client.delete(f"/api/events/{event['id']}", headers=admin).status_code == 409
