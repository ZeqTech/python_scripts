from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, EmailStr, ConfigDict, Field
from pydantic.alias_generators import to_snake
from typing import Annotated, Optional

DatetimeOptional = Annotated[Optional[datetime], Field(default=None)]


class BaseSchema(BaseModel):
    # convert user_id -> userId
    model_config = ConfigDict(
        alias_generator=to_snake,
        populate_by_name=True,
        from_attributes=True,
        extra="ignore",
    )


class PostResponse(BaseSchema):
    id: Decimal
    user_id: int
    deleted_date: DatetimeOptional
    title: str
    content: str


class UserResponse(BaseSchema):
    id: int
    username: str
    email: EmailStr
    role: str
    last_login: datetime
    preferences: dict[str, str | int | bool]

    posts: list[PostResponse]
