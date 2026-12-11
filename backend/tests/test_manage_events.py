import pytest

from tests.test_create_event import EVENT, auth_header


@pytest.fixture
def admin(client):
    return auth_header(client, "admin@example.com", role="admin")


@pytest.fixture
def event_url(client, admin):
    event = client.post("/api/events", json=EVENT, headers=admin).json()
    return f"/api/events/{event['id']}"


def test_admin_updates_event(client, admin, event_url):
    response = client.put(event_url, json={**EVENT, "name": "New Name"}, headers=admin)

    assert response.status_code == 200
    assert response.json()["name"] == "New Name"


def test_update_rejects_code_of_another_event(client, admin, event_url):
    client.post("/api/events", json={**EVENT, "code": "TAKEN"}, headers=admin)

    response = client.put(event_url, json={**EVENT, "code": "TAKEN"}, headers=admin)

    assert response.status_code == 409


def test_admin_deletes_event(client, admin, event_url):
    assert client.delete(event_url, headers=admin).status_code == 204
    assert client.get("/api/events", headers=admin).json() == []


def test_admin_adds_seats(client, admin, event_url):
    response = client.post(f"{event_url}/add-seats", json={"seats": 50}, headers=admin)

    assert response.status_code == 200
    assert response.json()["seats_available"] == EVENT["seats_available"] + 50


@pytest.mark.parametrize("seats", [0, -5, 1.5, "10"])
def test_add_seats_rejects_invalid_number(client, admin, event_url, seats):
    response = client.post(f"{event_url}/add-seats", json={"seats": seats}, headers=admin)

    assert response.status_code == 422


def test_unknown_event_returns_404(client, admin):
    assert client.put("/api/events/999", json=EVENT, headers=admin).status_code == 404
    assert client.delete("/api/events/999", headers=admin).status_code == 404


def test_normal_user_cannot_manage_events(client, event_url):
    user = auth_header(client, "user@example.com")

    assert client.put(event_url, json=EVENT, headers=user).status_code == 403
    assert client.delete(event_url, headers=user).status_code == 403
    response = client.post(f"{event_url}/add-seats", json={"seats": 5}, headers=user)
    assert response.status_code == 403
