from sqlalchemy import Column, ForeignKey, Integer, String, Text

from .xosial_database import Base


class XosialUser(Base):
    __tablename__ = "xosial_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(200), nullable=False)
    password = Column(String(100), nullable=False)
    role = Column(String(20), nullable=False)  # "victim" | "attacker"
    bio = Column(Text, nullable=False, default="")


class XosialSession(Base):
    __tablename__ = "xosial_sessions"

    token = Column(String(64), primary_key=True)
    user_id = Column(Integer, ForeignKey("xosial_users.id"), nullable=False)
    created_at = Column(String(30), nullable=False)
