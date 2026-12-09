from fastapi import APIRouter

from app.models.enums import TicketPriority, TicketStatus
from app.schemas.common import MetaOut

router = APIRouter(tags=["Catálogos"])


@router.get("/meta", response_model=MetaOut)
def get_meta():
    """Valores válidos de prioridad y estado para los filtros del front."""
    return MetaOut(priorities=list(TicketPriority), statuses=list(TicketStatus))
