from app.database import get_db
from app.main import app

EMAIL = "boss@example.com"


def make_admin(password):
    from app.create_admin import create_admin  # inside, so only these tests fail before it exists

    for db in app.dependency_overrides[get_db]():
        create_admin(db, EMAIL, password)


def role_after_login(client, password):
    response = client.post("/api/auth/login", json={"email": EMAIL, "password": password})
    assert response.status_code == 200
    import jwt

    return jwt.decode(response.json()["access_token"], options={"verify_signature": False})["role"]


def test_creates_new_admin(client):
    make_admin("adminpass123")

    assert role_after_login(client, "adminpass123") == "admin"


def test_promotes_existing_user_and_resets_password(client):
    client.post("/api/auth/register", json={"email": EMAIL, "password": "oldpass123"})

    make_admin("adminpass123")

    assert role_after_login(client, "adminpass123") == "admin"
