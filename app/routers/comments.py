from fastapi import APIRouter, status

from app.core.deps import CurrentUser, DbSession
from app.schemas.comment import CommentCreate, CommentOut
from app.services import comment_service

router = APIRouter(prefix="/tickets/{ticket_id}/comments", tags=["Comentarios"])


@router.get("", response_model=list[CommentOut])
def list_comments(ticket_id: int, db: DbSession, user: CurrentUser):
    """Comentarios del ticket en orden cronológico (autor del ticket o admin)."""
    return comment_service.list_comments(db, user, ticket_id)


@router.post("", response_model=CommentOut, status_code=status.HTTP_201_CREATED)
def create_comment(ticket_id: int, data: CommentCreate, db: DbSession, user: CurrentUser):
    """Agrega un comentario de seguimiento. No se permite en tickets cerrados."""
    return comment_service.create_comment(db, user, ticket_id, data)
