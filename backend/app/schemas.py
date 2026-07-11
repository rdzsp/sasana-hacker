from pydantic import BaseModel, ConfigDict


class NewsArticleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    summary: str
    body: str
    date: str
    image_url: str | None = None


class NewsSearchResult(BaseModel):
    raw_query: str
    count: int
    results: list[NewsArticleOut]
