from pydantic import Field, field_validator

from app.schemas.common import InputSchema, OutputSchema


class CategoryCreate(InputSchema):
    name: str = Field(min_length=2, max_length=50)
    description: str | None = Field(default=None, max_length=500)


class CategoryUpdate(InputSchema):
    """Todos los campos son opcionales: solo se actualiza lo que se envía."""

    name: str | None = Field(default=None, min_length=2, max_length=50)
    description: str | None = Field(default=None, max_length=500)

    @field_validator("name")
    @classmethod
    def name_not_null(cls, value: str | None) -> str:
        # Se puede omitir, pero no mandar null: la columna es obligatoria.
        if value is None:
            raise ValueError("El nombre no puede ser nulo.")
        return value


class CategoryOut(OutputSchema):
    id: int
    name: str
    description: str | None
