from enum import StrEnum


class UserRole(StrEnum):
    ADMIN = "admin"
    USER = "user"


class TicketPriority(StrEnum):
    LOW = "baja"
    MEDIUM = "media"
    HIGH = "alta"
    CRITICAL = "critica"


class TicketStatus(StrEnum):
    OPEN = "abierto"
    IN_PROGRESS = "en_progreso"
    RESOLVED = "resuelto"
    CLOSED = "cerrado"
