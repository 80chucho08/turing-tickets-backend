from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError
from app.models.enums import TicketStatus
from app.models.ticket import Comment
from app.models.user import User
from app.schemas.comment import CommentCreate
from app.services.ticket_service import get_ticket


def list_comments(db: Session, user: User, ticket_id: int) -> Sequence[Comment]:
    # get_ticket aplica los mismos permisos: el autor del ticket o un admin.
    get_ticket(db, user, ticket_id)
    query = select(Comment).where(Comment.ticket_id == ticket_id).order_by(Comment.created_at, Comment.id)
    return db.scalars(query).all()


def create_comment(db: Session, user: User, ticket_id: int, data: CommentCreate) -> Comment:
    ticket = get_ticket(db, user, ticket_id)
    if ticket.status == TicketStatus.CLOSED:
        raise ConflictError("El ticket está cerrado; ya no admite comentarios.")

    comment = Comment(ticket_id=ticket.id, user_id=user.id, body=data.body)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment
