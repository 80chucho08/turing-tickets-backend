from fastapi.testclient import TestClient

from app.models import Category, TicketPriority, TicketStatus, User

NEW_TICKET = {
    "title": "No tengo acceso a la VPN",
    "description": "Desde ayer la VPN rechaza mi usuario y contraseña.",
}


# --- Crear ---


def test_user_creates_ticket_as_open(client: TestClient, user: User, user_headers: dict[str, str], category: Category):
    response = client.post("/tickets", json=NEW_TICKET | {"category_id": category.id}, headers=user_headers)

    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "abierto"
    assert body["priority"] == "media"  # valor por defecto
    assert body["author"]["id"] == user.id
    assert body["assignee"] is None


def test_create_ticket_cannot_set_status(client: TestClient, user_headers: dict[str, str], category: Category):
    response = client.post(
        "/tickets", json=NEW_TICKET | {"category_id": category.id, "status": "cerrado"}, headers=user_headers
    )

    assert response.status_code == 422


def test_create_ticket_with_missing_category_returns_404(client: TestClient, user_headers: dict[str, str]):
    response = client.post("/tickets", json=NEW_TICKET | {"category_id": 9999}, headers=user_headers)

    assert response.status_code == 404


def test_create_ticket_validates_lengths(client: TestClient, user_headers: dict[str, str], category: Category):
    response = client.post(
        "/tickets", json={"title": "VPN", "description": "corta", "category_id": category.id}, headers=user_headers
    )

    assert response.status_code == 422


def test_create_ticket_requires_login(client: TestClient, category: Category):
    assert client.post("/tickets", json=NEW_TICKET | {"category_id": category.id}).status_code == 401


# --- Listar ---


def test_user_only_sees_own_tickets(
    client: TestClient, user: User, other_user: User, user_headers: dict[str, str], make_ticket
):
    own = make_ticket(user)
    make_ticket(other_user)

    body = client.get("/tickets", headers=user_headers).json()

    assert body["total"] == 1
    assert [t["id"] for t in body["items"]] == [own.id]


def test_admin_sees_all_tickets(client: TestClient, user: User, other_user: User, admin_headers: dict[str, str], make_ticket):
    make_ticket(user)
    make_ticket(other_user)

    assert client.get("/tickets", headers=admin_headers).json()["total"] == 2


def test_list_filters_by_status_priority_and_search(
    client: TestClient, user: User, user_headers: dict[str, str], make_ticket
):
    match = make_ticket(user, title="Monitor parpadea", priority=TicketPriority.HIGH, status=TicketStatus.IN_PROGRESS)
    make_ticket(user, title="Monitor no enciende", priority=TicketPriority.LOW, status=TicketStatus.IN_PROGRESS)
    make_ticket(user, title="Teclado sin respuesta", priority=TicketPriority.HIGH, status=TicketStatus.OPEN)

    params = {"status": "en_progreso", "priority": "alta", "search": "monitor"}
    body = client.get("/tickets", params=params, headers=user_headers).json()

    assert [t["id"] for t in body["items"]] == [match.id]


def test_list_paginates(client: TestClient, user: User, user_headers: dict[str, str], make_ticket):
    for _ in range(7):
        make_ticket(user)

    body = client.get("/tickets", params={"page": 2, "limit": 3}, headers=user_headers).json()

    assert body["total"] == 7
    assert body["pages"] == 3
    assert body["page"] == 2
    assert len(body["items"]) == 3


def test_list_rejects_invalid_filters(client: TestClient, user_headers: dict[str, str]):
    response = client.get("/tickets", params={"status": "pendiente", "limit": 100}, headers=user_headers)

    assert response.status_code == 422


# --- Detalle ---


def test_author_gets_own_ticket(client: TestClient, user: User, user_headers: dict[str, str], make_ticket):
    ticket = make_ticket(user)

    response = client.get(f"/tickets/{ticket.id}", headers=user_headers)

    assert response.status_code == 200
    assert response.json()["category"]["name"] == "Hardware"


def test_user_cannot_see_others_ticket(client: TestClient, other_user: User, user_headers: dict[str, str], make_ticket):
    ticket = make_ticket(other_user)

    assert client.get(f"/tickets/{ticket.id}", headers=user_headers).status_code == 403


def test_missing_ticket_returns_404(client: TestClient, user_headers: dict[str, str]):
    assert client.get("/tickets/9999", headers=user_headers).status_code == 404


# --- Editar ---


def test_author_edits_open_ticket(client: TestClient, user: User, user_headers: dict[str, str], make_ticket):
    ticket = make_ticket(user)

    response = client.put(f"/tickets/{ticket.id}", json={"priority": "alta"}, headers=user_headers)

    assert response.status_code == 200
    assert response.json()["priority"] == "alta"


def test_author_cannot_change_status(client: TestClient, user: User, user_headers: dict[str, str], make_ticket):
    ticket = make_ticket(user)

    response = client.put(f"/tickets/{ticket.id}", json={"status": "resuelto"}, headers=user_headers)

    assert response.status_code == 403


def test_author_cannot_edit_ticket_in_progress(client: TestClient, user: User, user_headers: dict[str, str], make_ticket):
    ticket = make_ticket(user, status=TicketStatus.IN_PROGRESS)

    response = client.put(f"/tickets/{ticket.id}", json={"title": "Nuevo título"}, headers=user_headers)

    assert response.status_code == 403


def test_user_cannot_edit_others_ticket(client: TestClient, other_user: User, user_headers: dict[str, str], make_ticket):
    ticket = make_ticket(other_user)

    response = client.put(f"/tickets/{ticket.id}", json={"title": "Nuevo título"}, headers=user_headers)

    assert response.status_code == 403


def test_update_rejects_null_title(client: TestClient, user: User, user_headers: dict[str, str], make_ticket):
    ticket = make_ticket(user)

    response = client.put(f"/tickets/{ticket.id}", json={"title": None}, headers=user_headers)

    assert response.status_code == 422


def test_admin_changes_status_and_assigns(
    client: TestClient, user: User, admin: User, admin_headers: dict[str, str], make_ticket
):
    ticket = make_ticket(user)

    response = client.put(
        f"/tickets/{ticket.id}", json={"status": "en_progreso", "assigned_to": admin.id}, headers=admin_headers
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "en_progreso"
    assert body["assignee"]["id"] == admin.id


def test_admin_unassigns_with_null(client: TestClient, user: User, admin: User, admin_headers: dict[str, str], make_ticket):
    ticket = make_ticket(user, assigned_to=admin.id)

    response = client.put(f"/tickets/{ticket.id}", json={"assigned_to": None}, headers=admin_headers)

    assert response.status_code == 200
    assert response.json()["assignee"] is None


def test_cannot_assign_to_non_admin(client: TestClient, user: User, admin_headers: dict[str, str], make_ticket):
    ticket = make_ticket(user)

    response = client.put(f"/tickets/{ticket.id}", json={"assigned_to": user.id}, headers=admin_headers)

    assert response.status_code == 400


# --- Eliminar ---


def test_admin_deletes_ticket(client: TestClient, user: User, admin_headers: dict[str, str], make_ticket):
    ticket = make_ticket(user)

    assert client.delete(f"/tickets/{ticket.id}", headers=admin_headers).status_code == 204
    assert client.get(f"/tickets/{ticket.id}", headers=admin_headers).status_code == 404


def test_user_cannot_delete_ticket(client: TestClient, user: User, user_headers: dict[str, str], make_ticket):
    ticket = make_ticket(user)

    assert client.delete(f"/tickets/{ticket.id}", headers=user_headers).status_code == 403
