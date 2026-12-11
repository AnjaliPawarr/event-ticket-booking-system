from datetime import datetime, timedelta, timezone

import pytest

from tests.test_create_event import EVENT, auth_header


def at(days):
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()


@pytest.fixture
def user(client):
    """Seed one past and two upcoming events, then return a normal user's header."""
    admin = auth_header(client, "admin@example.com", role="admin")
    events = [
        {"code": "OLD", "name": "Old Show", "starts_at": at(-1)},
        {"code": "TECH", "name": "Tech Summit", "venue": "Expo Centre",
         "category": "conference", "price": 1500, "starts_at": at(20)},
        {"code": "ROCK", "name": "Rock Night", "starts_at": at(5)},
    ]
    for event in events:
        client.post("/api/events", json={**EVENT, **event}, headers=admin)
    return auth_header(client, "user@example.com")


def codes(response):
    assert response.status_code == 200
    return [event["code"] for event in response.json()]


def test_list_requires_token(client):
    assert client.get("/api/events").status_code == 401


def test_list_shows_only_upcoming_events_soonest_first(client, user):
    assert codes(client.get("/api/events", headers=user)) == ["ROCK", "TECH"]


@pytest.mark.parametrize(
    "params, expected",
    [
        ({"name": "rock"}, ["ROCK"]),
        ({"venue": "expo"}, ["TECH"]),
        ({"category": "conference"}, ["TECH"]),
        ({"min_price": 1000}, ["TECH"]),
        ({"max_price": 499}, ["ROCK"]),
        ({"date_to": at(10)[:10]}, ["ROCK"]),
        ({"date_from": at(10)[:10]}, ["TECH"]),
        ({"name": "nothing"}, []),
    ],
)
def test_search_filters(client, user, params, expected):
    response = client.get("/api/events/search", params=params, headers=user)

    assert codes(response) == expected
