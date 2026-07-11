from sqlalchemy import Column, Integer, String, Text

from .database import Base


class NewsArticle(Base):
    __tablename__ = "teklom_news_articles"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    summary = Column(String(400), nullable=False)
    body = Column(Text, nullable=False)
    date = Column(String(20), nullable=False)
    image_url = Column(String(300), nullable=True)
