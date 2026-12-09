from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, ForbiddenError, UnauthorizedError
from app.core.security import create_access_token, hash_password, verify_password
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.auth import LoginRequest, TokenOut
from app.schemas.user import UserCreate, UserOut


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email))


def register_user(db: Session, data: UserCreate) -> User:
    """Crea una cuenta nueva. El registro público siempre asigna el rol 'user'."""
    if get_user_by_email(db, data.email) is not None:
        raise ConflictError("Ya existe una cuenta con ese email.")

    user = User(
        name=data.name,
        email=data.email,
        password_hash=hash_password(data.password),
        role=UserRole.USER,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def login(db: Session, data: LoginRequest) -> TokenOut:
    """Valida credenciales y regresa el JWT junto con los datos del usuario."""
    user = get_user_by_email(db, data.email)
    # Mismo mensaje si el email no existe o la contraseña es incorrecta,
    # para no revelar qué emails están registrados.
    if user is None or not verify_password(data.password, user.password_hash):
        raise UnauthorizedError("Email o contraseña incorrectos.")
    if not user.is_active:
        raise ForbiddenError("La cuenta está desactivada.")

    token = create_access_token(user.id, user.role.value)
    return TokenOut(access_token=token, user=UserOut.model_validate(user))
