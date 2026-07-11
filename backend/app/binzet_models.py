from sqlalchemy import Column, ForeignKey, Integer, String, Text

from .binzet_database import Base


class BinzetUser(Base):
    __tablename__ = "binzet_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(200), nullable=False)
    password = Column(String(100), nullable=False)
    role = Column(String(20), nullable=False)  # "victim" | "attacker"


class BinzetSession(Base):
    __tablename__ = "binzet_sessions"

    token = Column(String(64), primary_key=True)
    user_id = Column(Integer, ForeignKey("binzet_users.id"), nullable=False)
    created_at = Column(String(30), nullable=False)


class BinzetNewsArticle(Base):
    __tablename__ = "binzet_news_articles"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    summary = Column(String(400), nullable=False)
    body = Column(Text, nullable=False)
    date = Column(String(20), nullable=False)
    image_url = Column(String(300), nullable=True)
