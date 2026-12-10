from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import UserRole
from app.models.user import User


def list_users(db: Session, role: UserRole | None = None, only_active: bool = True) -> Sequence[User]:
    """Usuarios ordenados por nombre; el front lo usa para elegir a quién asignar un ticket."""
    query = select(User).order_by(User.name)
    if role is not None:
        query = query.where(User.role == role)
    if only_active:
        query = query.where(User.is_active.is_(True))
    return db.scalars(query).all()
