import pytest

USER = {"email": "anu@example.com", "password": "secret123"}


@pytest.fixture
def registered(client):
    client.post("/api/auth/register", json=USER)
    return client


def test_login_returns_token(registered):
    response = registered.post("/api/auth/login", json=USER)

    assert response.status_code == 200
    assert response.json()["access_token"]
    assert response.json()["token_type"] == "bearer"


def test_wrong_password_and_unknown_email_look_the_same(registered):
    wrong_password = registered.post("/api/auth/login", json={**USER, "password": "wrongpass1"})
    unknown_email = registered.post("/api/auth/login", json={**USER, "email": "no@example.com"})

    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()
