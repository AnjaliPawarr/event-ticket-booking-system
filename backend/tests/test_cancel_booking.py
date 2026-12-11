from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import pytest

from tests.test_booking import book, create_event, seats_left
from tests.test_create_event import EVENT, auth_header


@pytest.fixture
def admin(client):
    return auth_header(client, "admin@example.com", role="admin")


@pytest.fixture
def user(client):
    return auth_header(client, "user@example.com")


@pytest.fixture
def booking(client, admin, user):
    event = create_event(client, admin)
    return book(client, user, event["id"], 2).json()


def cancel(client, headers, booking_id):
    return client.post(f"/api/bookings/{booking_id}/cancel", headers=headers)


def test_owner_cancels_and_seats_return(client, user, booking):
    response = cancel(client, user, booking["id"])

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    assert seats_left(client, user) == 100


def test_parallel_cancels_return_seats_once(client, user, booking):
    with ThreadPoolExecutor(max_workers=5) as pool:
        results = pool.map(lambda _: cancel(client, user, booking["id"]).status_code, range(5))

    assert sorted(results) == [200, 409, 409, 409, 409]
    assert seats_left(client, user) == 100


def test_only_the_owner_can_cancel(client, admin, user, booking):
    assert cancel(client, admin, booking["id"]).status_code == 403
    assert seats_left(client, user) == 98


def test_cannot_cancel_after_event_starts(client, admin, user, booking):
    yesterday = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
    client.put(
        f"/api/events/{booking['event_id']}",
        json={**EVENT, "starts_at": yesterday},
        headers=admin,
    )

    assert cancel(client, user, booking["id"]).status_code == 400


def test_unknown_booking_returns_404(client, user):
    assert cancel(client, user, 999).status_code == 404
