from pydantic import BaseModel


class LoginRequest(BaseModel):
    username: str
    password: str


class ProfileUpdateRequest(BaseModel):
    email: str
    full_name: str


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    role: str
    full_name: str
    csrf_token: str
