from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models.category import Category
from app.models.ticket import Ticket
from app.schemas.category import CategoryCreate, CategoryUpdate


def list_categories(db: Session) -> Sequence[Category]:
    return db.scalars(select(Category).order_by(Category.name)).all()


def get_category(db: Session, category_id: int) -> Category:
    category = db.get(Category, category_id)
    if category is None:
        raise NotFoundError("La categoría no existe.")
    return category


def _ensure_name_available(db: Session, name: str, exclude_id: int | None = None) -> None:
    """Evita nombres repetidos sin importar mayúsculas ("Redes" y "redes")."""
    query = select(Category.id).where(func.lower(Category.name) == name.lower())
    if exclude_id is not None:
        query = query.where(Category.id != exclude_id)
    if db.scalar(query) is not None:
        raise ConflictError("Ya existe una categoría con ese nombre.")


def create_category(db: Session, data: CategoryCreate) -> Category:
    _ensure_name_available(db, data.name)
    category = Category(**data.model_dump())
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


def update_category(db: Session, category_id: int, data: CategoryUpdate) -> Category:
    category = get_category(db, category_id)
    # exclude_unset: solo los campos que el cliente envió de verdad.
    changes = data.model_dump(exclude_unset=True)
    if "name" in changes:
        _ensure_name_available(db, changes["name"], exclude_id=category_id)
    for field, value in changes.items():
        setattr(category, field, value)
    db.commit()
    db.refresh(category)
    return category


def delete_category(db: Session, category_id: int) -> None:
    category = get_category(db, category_id)
    in_use = db.scalar(select(func.count()).select_from(Ticket).where(Ticket.category_id == category_id))
    if in_use:
        raise ConflictError(f"No se puede eliminar: la categoría tiene {in_use} ticket(s).")
    db.delete(category)
    db.commit()
