import math

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError, ForbiddenError, NotFoundError
from app.models.enums import TicketStatus, UserRole
from app.models.ticket import Ticket
from app.models.user import User
from app.schemas.common import Page
from app.schemas.ticket import TicketCreate, TicketFilters, TicketOut, TicketUpdate
from app.services.category_service import get_category

# Campos que el autor (rol user) puede editar en su propio ticket.
USER_EDITABLE_FIELDS = {"title", "description", "priority", "category_id"}


def _is_admin(user: User) -> bool:
    return user.role == UserRole.ADMIN


def _apply_filters(query: Select, user: User, filters: TicketFilters) -> Select:
    # Un user solo ve sus propios tickets; el admin ve todos.
    if not _is_admin(user):
        query = query.where(Ticket.created_by == user.id)
    if filters.category_id is not None:
        query = query.where(Ticket.category_id == filters.category_id)
    if filters.status is not None:
        query = query.where(Ticket.status == filters.status)
    if filters.priority is not None:
        query = query.where(Ticket.priority == filters.priority)
    if filters.search:
        query = query.where(Ticket.title.ilike(f"%{filters.search}%"))
    return query


def list_tickets(db: Session, user: User, filters: TicketFilters) -> Page[TicketOut]:
    total = db.scalar(_apply_filters(select(func.count(Ticket.id)), user, filters)) or 0

    query = (
        _apply_filters(select(Ticket), user, filters)
        .order_by(Ticket.created_at.desc(), Ticket.id.desc())
        .offset((filters.page - 1) * filters.limit)
        .limit(filters.limit)
    )
    tickets = db.scalars(query).unique().all()

    return Page[TicketOut](
        items=[TicketOut.model_validate(t) for t in tickets],
        total=total,
        page=filters.page,
        limit=filters.limit,
        pages=math.ceil(total / filters.limit) if total else 0,
    )


def get_ticket(db: Session, user: User, ticket_id: int) -> Ticket:
    ticket = db.get(Ticket, ticket_id)
    if ticket is None:
        raise NotFoundError("El ticket no existe.")
    if not _is_admin(user) and ticket.created_by != user.id:
        raise ForbiddenError("No tienes acceso a este ticket.")
    return ticket


def create_ticket(db: Session, user: User, data: TicketCreate) -> Ticket:
    get_category(db, data.category_id)  # 404 si la categoría no existe
    ticket = Ticket(**data.model_dump(), created_by=user.id)
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


def _validate_assignee(db: Session, user_id: int) -> None:
    """Solo se puede asignar a un admin activo (el personal de soporte)."""
    assignee = db.get(User, user_id)
    if assignee is None or not assignee.is_active or assignee.role != UserRole.ADMIN:
        raise AppError("Solo se puede asignar a un administrador activo.")


def update_ticket(db: Session, user: User, ticket_id: int, data: TicketUpdate) -> Ticket:
    ticket = get_ticket(db, user, ticket_id)
    changes = data.model_dump(exclude_unset=True)

    if not _is_admin(user):
        forbidden = set(changes) - USER_EDITABLE_FIELDS
        if forbidden:
            raise ForbiddenError(f"No puedes modificar: {', '.join(sorted(forbidden))}.")
        if ticket.status != TicketStatus.OPEN:
            raise ForbiddenError("Solo puedes editar tickets en estado 'abierto'.")

    if "category_id" in changes:
        get_category(db, changes["category_id"])
    if changes.get("assigned_to") is not None:
        _validate_assignee(db, changes["assigned_to"])

    for field, value in changes.items():
        setattr(ticket, field, value)
    db.commit()
    db.refresh(ticket)
    return ticket


def delete_ticket(db: Session, ticket_id: int) -> None:
    """Solo admin (lo controla el router). Los comentarios se borran en cascada."""
    ticket = db.get(Ticket, ticket_id)
    if ticket is None:
        raise NotFoundError("El ticket no existe.")
    db.delete(ticket)
    db.commit()
