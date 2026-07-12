from sqlalchemy import Column, ForeignKey, Integer, String, Text

from .sematin_database import Base


class SematinUser(Base):
    __tablename__ = "sematin_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(200), nullable=False)
    password = Column(String(100), nullable=False)
    role = Column(String(20), nullable=False)  # "victim" | "attacker"
    full_name = Column(String(100), nullable=False, default="")
    bio = Column(Text, nullable=False, default="")


class SematinSession(Base):
    __tablename__ = "sematin_sessions"

    token = Column(String(64), primary_key=True)
    user_id = Column(Integer, ForeignKey("sematin_users.id"), nullable=False)
    created_at = Column(String(30), nullable=False)


class SematinComment(Base):
    __tablename__ = "sematin_comments"

    id = Column(Integer, primary_key=True, index=True)
    pin_id = Column(String(50), nullable=False, index=True)
    username = Column(String(50), nullable=False)
    body = Column(Text, nullable=False)
    created_at = Column(String(30), nullable=False)
