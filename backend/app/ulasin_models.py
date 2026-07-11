from sqlalchemy import Column, ForeignKey, Integer, String, Text

from .ulasin_database import Base


class UlasinUser(Base):
    __tablename__ = "ulasin_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(200), nullable=False)
    password = Column(String(100), nullable=False)
    role = Column(String(20), nullable=False)  # "victim" | "attacker"


class UlasinSession(Base):
    __tablename__ = "ulasin_sessions"

    token = Column(String(64), primary_key=True)
    user_id = Column(Integer, ForeignKey("ulasin_users.id"), nullable=False)
    created_at = Column(String(30), nullable=False)


class UlasinReview(Base):
    __tablename__ = "ulasin_reviews"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(String(50), nullable=False, index=True)
    reviewer_name = Column(String(50), nullable=False)
    body = Column(Text, nullable=False)
    created_at = Column(String(30), nullable=False)
