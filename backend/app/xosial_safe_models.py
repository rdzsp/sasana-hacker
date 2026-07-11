from sqlalchemy import Column, ForeignKey, Integer, String, Text

from .xosial_safe_database import Base


class XosialSafeUser(Base):
    __tablename__ = "xosial_safe_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(200), nullable=False)
    password = Column(String(100), nullable=False)
    role = Column(String(20), nullable=False)  # "victim" | "attacker"
    bio = Column(Text, nullable=False, default="")


class XosialSafeSession(Base):
    __tablename__ = "xosial_safe_sessions"

    token = Column(String(64), primary_key=True)
    user_id = Column(Integer, ForeignKey("xosial_safe_users.id"), nullable=False)
    created_at = Column(String(30), nullable=False)
