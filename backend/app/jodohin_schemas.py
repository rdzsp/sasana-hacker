from pydantic import BaseModel, ConfigDict


class LoginRequest(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    role: str
    bio: str
    age: int
    visibility: str


class PublicProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    username: str
    age: int
    bio: str
