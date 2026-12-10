from fastapi.testclient import TestClient

from app.models import Category, User


def test_list_categories_is_public(client: TestClient, category: Category):
    response = client.get("/categories")

    assert response.status_code == 200
    assert [c["name"] for c in response.json()] == ["Hardware"]


def test_get_missing_category_returns_404(client: TestClient):
    assert client.get("/categories/9999").status_code == 404


def test_admin_creates_category(client: TestClient, admin_headers: dict[str, str]):
    response = client.post("/categories", json={"name": "  Redes  ", "description": "Wifi y VPN"}, headers=admin_headers)

    assert response.status_code == 201
    assert response.json()["name"] == "Redes"  # se recortan los espacios


def test_user_cannot_create_category(client: TestClient, user_headers: dict[str, str]):
    response = client.post("/categories", json={"name": "Redes"}, headers=user_headers)

    assert response.status_code == 403


def test_create_category_without_token_returns_401(client: TestClient):
    assert client.post("/categories", json={"name": "Redes"}).status_code == 401


def test_duplicate_name_ignores_case(client: TestClient, admin_headers: dict[str, str], category: Category):
    response = client.post("/categories", json={"name": "hardware"}, headers=admin_headers)

    assert response.status_code == 409


def test_unknown_fields_are_rejected(client: TestClient, admin_headers: dict[str, str]):
    response = client.post("/categories", json={"name": "Redes", "color": "rojo"}, headers=admin_headers)

    assert response.status_code == 422


def test_admin_updates_only_sent_fields(client: TestClient, admin_headers: dict[str, str], category: Category):
    response = client.put(f"/categories/{category.id}", json={"name": "Equipos"}, headers=admin_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Equipos"
    assert body["description"] == "Equipos y periféricos"  # no se envió, no cambia


def test_update_rejects_null_name(client: TestClient, admin_headers: dict[str, str], category: Category):
    response = client.put(f"/categories/{category.id}", json={"name": None}, headers=admin_headers)

    assert response.status_code == 422


def test_admin_deletes_unused_category(client: TestClient, admin_headers: dict[str, str], category: Category):
    response = client.delete(f"/categories/{category.id}", headers=admin_headers)

    assert response.status_code == 204
    assert client.get(f"/categories/{category.id}").status_code == 404


def test_cannot_delete_category_with_tickets(
    client: TestClient, admin_headers: dict[str, str], category: Category, user: User, make_ticket
):
    make_ticket(user)

    response = client.delete(f"/categories/{category.id}", headers=admin_headers)

    assert response.status_code == 409
