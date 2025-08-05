from pydantic import BaseModel, EmailStr, ConfigDict
from pydantic.alias_generators import to_camel
from datetime import datetime

class BaseSchema(BaseModel):
    # convert userId -> user_id
    model_config = ConfigDict(
        alias_generator=to_camel,
        extra="ignore",
    )


class PostRequest(BaseSchema):
    user_id: int
    title: str
    content: str



class UserRequest(BaseSchema):
    username: str
    email: EmailStr
