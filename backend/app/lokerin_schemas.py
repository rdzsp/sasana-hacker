from pydantic import BaseModel, ConfigDict


class LoginRequest(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    role: str


class JobOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    company: str
    location: str
    salary_range: str
    date: str


class SearchRequest(BaseModel):
    q: str = ""


class JobSearchResult(BaseModel):
    raw_query: str
    count: int
    results: list[JobOut]
