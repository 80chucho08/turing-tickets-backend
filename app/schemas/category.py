from pydantic import Field

from app.schemas.common import InputSchema, OutputSchema


class CategoryCreate(InputSchema):
    name: str = Field(min_length=2, max_length=50)
    description: str | None = Field(default=None, max_length=500)


class CategoryUpdate(InputSchema):
    """Todos los campos son opcionales: solo se actualiza lo que se envía."""

    name: str | None = Field(default=None, min_length=2, max_length=50)
    description: str | None = Field(default=None, max_length=500)


class CategoryOut(OutputSchema):
    id: int
    name: str
    description: str | None
