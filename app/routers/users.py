from fastapi import APIRouter

from app.core.deps import AdminUser, DbSession
from app.models.enums import UserRole
from app.schemas.user import UserOut
from app.services import user_service

router = APIRouter(prefix="/users", tags=["Usuarios"])


@router.get("", response_model=list[UserOut])
def list_users(db: DbSession, _: AdminUser, role: UserRole | None = None, only_active: bool = True):
    """Solo admin. ?role=admin lista al personal de soporte al que se le pueden asignar tickets."""
    return user_service.list_users(db, role, only_active)
