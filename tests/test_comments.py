from fastapi.testclient import TestClient

from app.models import TicketStatus, User


def test_author_comments_own_ticket(client: TestClient, user: User, user_headers: dict[str, str], make_ticket):
    ticket = make_ticket(user)

    response = client.post(f"/tickets/{ticket.id}/comments", json={"body": "  ¿Alguna novedad?  "}, headers=user_headers)

    assert response.status_code == 201
    body = response.json()
    assert body["body"] == "¿Alguna novedad?"
    assert body["author"]["id"] == user.id


def test_admin_comments_any_ticket(client: TestClient, user: User, admin: User, admin_headers: dict[str, str], make_ticket):
    ticket = make_ticket(user)

    response = client.post(f"/tickets/{ticket.id}/comments", json={"body": "Lo reviso hoy."}, headers=admin_headers)

    assert response.status_code == 201
    assert response.json()["author"]["id"] == admin.id


def test_comments_are_listed_in_order(
    client: TestClient, user: User, user_headers: dict[str, str], admin_headers: dict[str, str], make_ticket
):
    ticket = make_ticket(user)
    url = f"/tickets/{ticket.id}/comments"
    client.post(url, json={"body": "Primero"}, headers=user_headers)
    client.post(url, json={"body": "Segundo"}, headers=admin_headers)

    response = client.get(url, headers=user_headers)

    assert response.status_code == 200
    assert [c["body"] for c in response.json()] == ["Primero", "Segundo"]


def test_user_cannot_read_comments_of_others_ticket(
    client: TestClient, other_user: User, user_headers: dict[str, str], make_ticket
):
    ticket = make_ticket(other_user)

    assert client.get(f"/tickets/{ticket.id}/comments", headers=user_headers).status_code == 403


def test_user_cannot_comment_others_ticket(client: TestClient, other_user: User, user_headers: dict[str, str], make_ticket):
    ticket = make_ticket(other_user)

    response = client.post(f"/tickets/{ticket.id}/comments", json={"body": "Hola"}, headers=user_headers)

    assert response.status_code == 403


def test_cannot_comment_closed_ticket(client: TestClient, user: User, user_headers: dict[str, str], make_ticket):
    ticket = make_ticket(user, status=TicketStatus.CLOSED)

    response = client.post(f"/tickets/{ticket.id}/comments", json={"body": "Sigue fallando"}, headers=user_headers)

    assert response.status_code == 409


def test_empty_comment_is_rejected(client: TestClient, user: User, user_headers: dict[str, str], make_ticket):
    ticket = make_ticket(user)

    response = client.post(f"/tickets/{ticket.id}/comments", json={"body": "   "}, headers=user_headers)

    assert response.status_code == 422


def test_comment_on_missing_ticket_returns_404(client: TestClient, user_headers: dict[str, str]):
    response = client.post("/tickets/9999/comments", json={"body": "Hola"}, headers=user_headers)

    assert response.status_code == 404
