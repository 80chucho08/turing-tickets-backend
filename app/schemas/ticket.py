from datetime import datetime

from pydantic import BaseModel, Field, field_validator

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
    # Este sí acepta null: sirve para quitar la asignación.
    assigned_to: int | None = Field(default=None, gt=0)

    @field_validator("title", "description", "priority", "status", "category_id")
    @classmethod
    def not_null(cls, value):
        # Se pueden omitir, pero no mandar null: las columnas son obligatorias.
        if value is None:
            raise ValueError("Este campo no puede ser nulo.")
        return value


class TicketFilters(BaseModel):
    """Parámetros de query de GET /tickets."""

    category_id: int | None = Field(default=None, gt=0)
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    search: str | None = Field(default=None, max_length=100, description="Busca en el título.")
    page: int = Field(default=1, ge=1)
    limit: int = Field(default=10, ge=1, le=50)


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
