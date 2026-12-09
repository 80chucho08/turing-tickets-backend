from typing import Annotated

from fastapi import APIRouter, Query, status

from app.core.deps import AdminUser, CurrentUser, DbSession
from app.schemas.common import Page
from app.schemas.ticket import TicketCreate, TicketFilters, TicketOut, TicketUpdate
from app.services import ticket_service

router = APIRouter(prefix="/tickets", tags=["Tickets"])


@router.get("", response_model=Page[TicketOut])
def list_tickets(filters: Annotated[TicketFilters, Query()], db: DbSession, user: CurrentUser):
    """Lista paginada y filtrable. Un user solo ve sus tickets; el admin ve todos."""
    return ticket_service.list_tickets(db, user, filters)


@router.get("/{ticket_id}", response_model=TicketOut)
def get_ticket(ticket_id: int, db: DbSession, user: CurrentUser):
    return ticket_service.get_ticket(db, user, ticket_id)


@router.post("", response_model=TicketOut, status_code=status.HTTP_201_CREATED)
def create_ticket(data: TicketCreate, db: DbSession, user: CurrentUser):
    return ticket_service.create_ticket(db, user, data)


@router.put("/{ticket_id}", response_model=TicketOut)
def update_ticket(ticket_id: int, data: TicketUpdate, db: DbSession, user: CurrentUser):
    """El autor edita título, descripción, prioridad y categoría mientras esté 'abierto'.
    El admin además cambia estado y asignación."""
    return ticket_service.update_ticket(db, user, ticket_id, data)


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket(ticket_id: int, db: DbSession, _: AdminUser):
    ticket_service.delete_ticket(db, ticket_id)
