from fastapi import APIRouter, status

from app.core.deps import CurrentUser, DbSession
from app.schemas.auth import LoginRequest, TokenOut
from app.schemas.user import UserCreate, UserOut
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(data: UserCreate, db: DbSession):
    """Crea una cuenta con rol 'user'."""
    return auth_service.register_user(db, data)


@router.post("/login", response_model=TokenOut)
def login(data: LoginRequest, db: DbSession):
    """Regresa un JWT para usar en el header Authorization: Bearer <token>."""
    return auth_service.login(db, data)


@router.get("/me", response_model=UserOut)
def me(user: CurrentUser):
    """Datos del usuario autenticado."""
    return user
