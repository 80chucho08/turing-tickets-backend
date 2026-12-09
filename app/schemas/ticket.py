from datetime import datetime

from pydantic import Field

from app.models.enums import TicketPriority, TicketStatus
from app.schemas.category import CategoryOut
from app.schemas.common import InputSchema, OutputSchema
from app.schemas.user import UserSummary


class TicketCreate(InputSchema):
    """El estado no se recibe: todo ticket nuevo nace como 'abierto'."""

    title: str = Field(min_length=5, max_length=150)
    description: str = Field(min_length=10, max_length=5000)
    priority: TicketPriority = TicketPriority.MEDIUM
    category_id: int = Field(gt=0)


class TicketUpdate(InputSchema):
    """Campos opcionales. Qué puede cambiar cada rol se decide en el servicio."""

    title: str | None = Field(default=None, min_length=5, max_length=150)
    description: str | None = Field(default=None, min_length=10, max_length=5000)
    priority: TicketPriority | None = None
    status: TicketStatus | None = None
    category_id: int | None = Field(default=None, gt=0)
    assigned_to: int | None = Field(default=None, gt=0)


class TicketOut(OutputSchema):
    id: int
    title: str
    description: str
    priority: TicketPriority
    status: TicketStatus
    category: CategoryOut
    author: UserSummary
    assignee: UserSummary | None
    created_at: datetime
    updated_at: datetime
