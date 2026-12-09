from datetime import datetime

from pydantic import EmailStr, Field, field_validator

from app.models.enums import UserRole
from app.schemas.common import InputSchema, OutputSchema

# bcrypt solo toma en cuenta los primeros 72 bytes de la contraseña.
BCRYPT_MAX_BYTES = 72


class UserCreate(InputSchema):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=BCRYPT_MAX_BYTES)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.lower()

    @field_validator("password")
    @classmethod
    def password_fits_bcrypt(cls, value: str) -> str:
        if len(value.encode("utf-8")) > BCRYPT_MAX_BYTES:
            raise ValueError(f"La contraseña no puede superar {BCRYPT_MAX_BYTES} bytes.")
        return value


class UserSummary(OutputSchema):
    """Versión corta del usuario para anidarla en tickets y comentarios."""

    id: int
    name: str


class UserOut(OutputSchema):
    id: int
    name: str
    email: EmailStr
    role: UserRole
    is_active: bool
    created_at: datetime
