from datetime import datetime

from pydantic import Field

from app.schemas.common import InputSchema, OutputSchema
from app.schemas.user import UserSummary


class CommentCreate(InputSchema):
    body: str = Field(min_length=1, max_length=2000)


class CommentOut(OutputSchema):
    id: int
    ticket_id: int
    body: str
    author: UserSummary
    created_at: datetime
