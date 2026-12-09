from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.schemas.common import InputSchema
from app.schemas.user import UserOut


class LoginRequest(InputSchema):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.lower()


class TokenOut(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    user: UserOut
