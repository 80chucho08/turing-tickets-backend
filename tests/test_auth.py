from fastapi.testclient import TestClient

from app.models import User
from tests.conftest import PASSWORD


def test_register_creates_user_with_user_role(client: TestClient):
    response = client.post(
        "/auth/register",
        json={"name": "Nuevo Usuario", "email": "Nuevo@Test.com", "password": "secreta123"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "nuevo@test.com"  # se normaliza a minúsculas
    assert body["role"] == "user"
    assert "password" not in body and "password_hash" not in body


def test_register_rejects_duplicate_email(client: TestClient, user: User):
    response = client.post(
        "/auth/register",
        json={"name": "Otra María", "email": user.email, "password": "secreta123"},
    )

    assert response.status_code == 409


def test_register_validates_input(client: TestClient):
    response = client.post("/auth/register", json={"name": "A", "email": "no-es-email", "password": "corta"})

    assert response.status_code == 422


def test_login_returns_token_and_user(client: TestClient, user: User):
    response = client.post("/auth/login", json={"email": user.email, "password": PASSWORD})

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["user"]["id"] == user.id


def test_login_with_wrong_password_returns_401(client: TestClient, user: User):
    response = client.post("/auth/login", json={"email": user.email, "password": "incorrecta"})

    assert response.status_code == 401


def test_login_inactive_user_returns_403(client: TestClient, user: User):
    user.is_active = False

    response = client.post("/auth/login", json={"email": user.email, "password": PASSWORD})

    assert response.status_code == 403


def test_me_returns_current_user(client: TestClient, user: User, user_headers: dict[str, str]):
    response = client.get("/auth/me", headers=user_headers)

    assert response.status_code == 200
    assert response.json()["email"] == user.email


def test_me_without_token_returns_401(client: TestClient):
    assert client.get("/auth/me").status_code == 401


def test_me_with_invalid_token_returns_401(client: TestClient):
    response = client.get("/auth/me", headers={"Authorization": "Bearer token-falso"})

    assert response.status_code == 401
