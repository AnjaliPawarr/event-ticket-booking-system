URL = "/api/auth/register"
USER = {"email": "anu@example.com", "password": "secret123"}


def test_register_creates_user_without_exposing_password(client):
    response = client.post(URL, json=USER)

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == USER["email"]
    assert body["role"] == "user"
    assert "password" not in body and "password_hash" not in body


def test_register_rejects_duplicate_email(client):
    client.post(URL, json=USER)

    response = client.post(URL, json=USER)

    assert response.status_code == 409


def test_register_ignores_role_sent_by_client(client):
    response = client.post(URL, json={**USER, "role": "admin"})

    assert response.status_code == 201
    assert response.json()["role"] == "user"


def test_register_rejects_short_password(client):
    response = client.post(URL, json={**USER, "password": "123"})

    assert response.status_code == 422
