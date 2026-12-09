from pydantic import BaseModel, ConfigDict

from app.models.enums import TicketPriority, TicketStatus


class InputSchema(BaseModel):
    """Base de los schemas de entrada: limpia espacios y rechaza campos desconocidos."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class OutputSchema(BaseModel):
    """Base de los schemas de salida: permite construirlos desde modelos de SQLAlchemy."""

    model_config = ConfigDict(from_attributes=True)


class Page[T](BaseModel):
    """Respuesta paginada genérica."""

    items: list[T]
    total: int
    page: int
    limit: int
    pages: int


class MetaOut(BaseModel):
    """Valores válidos de prioridad y estado, para llenar los filtros del front."""

    priorities: list[TicketPriority]
    statuses: list[TicketStatus]
