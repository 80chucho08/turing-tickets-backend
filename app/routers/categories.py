from fastapi import APIRouter, status

from app.core.deps import AdminUser, DbSession
from app.schemas.category import CategoryCreate, CategoryOut, CategoryUpdate
from app.services import category_service

router = APIRouter(prefix="/categories", tags=["Categorías"])


@router.get("", response_model=list[CategoryOut])
def list_categories(db: DbSession):
    """Público: lo usa el front para los filtros."""
    return category_service.list_categories(db)


@router.get("/{category_id}", response_model=CategoryOut)
def get_category(category_id: int, db: DbSession):
    return category_service.get_category(db, category_id)


@router.post("", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def create_category(data: CategoryCreate, db: DbSession, _: AdminUser):
    return category_service.create_category(db, data)


@router.put("/{category_id}", response_model=CategoryOut)
def update_category(category_id: int, data: CategoryUpdate, db: DbSession, _: AdminUser):
    return category_service.update_category(db, category_id, data)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: int, db: DbSession, _: AdminUser):
    """Solo si ningún ticket usa la categoría."""
    category_service.delete_category(db, category_id)
