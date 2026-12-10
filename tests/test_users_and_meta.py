from fastapi.testclient import TestClient

from app.models import User


def test_admin_lists_admins(client: TestClient, admin: User, user: User, admin_headers: dict[str, str]):
    response = client.get("/users", params={"role": "admin"}, headers=admin_headers)

    assert response.status_code == 200
    assert [u["id"] for u in response.json()] == [admin.id]


def test_list_users_hides_inactive_by_default(
    client: TestClient, admin: User, user: User, other_user: User, admin_headers: dict[str, str]
):
    other_user.is_active = False

    active = client.get("/users", headers=admin_headers).json()
    everyone = client.get("/users", params={"only_active": False}, headers=admin_headers).json()

    assert other_user.id not in [u["id"] for u in active]
    assert len(everyone) == 3


def test_user_cannot_list_users(client: TestClient, user_headers: dict[str, str]):
    assert client.get("/users", headers=user_headers).status_code == 403


def test_list_users_rejects_unknown_role(client: TestClient, admin_headers: dict[str, str]):
    assert client.get("/users", params={"role": "superadmin"}, headers=admin_headers).status_code == 422


def test_meta_returns_priorities_and_statuses(client: TestClient):
    response = client.get("/meta")

    assert response.status_code == 200
    assert response.json() == {
        "priorities": ["baja", "media", "alta", "critica"],
        "statuses": ["abierto", "en_progreso", "resuelto", "cerrado"],
    }
