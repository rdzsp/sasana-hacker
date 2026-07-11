from sqlalchemy import Column, ForeignKey, Integer, String, Text

from .jodohin_database import Base


class JodohinUser(Base):
    __tablename__ = "jodohin_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(100), nullable=False)
    role = Column(String(20), nullable=False)  # "victim" | "attacker"
    bio = Column(Text, nullable=False, default="")
    age = Column(Integer, nullable=False, default=25)
    visibility = Column(String(10), nullable=False, default="public")  # "public" | "private"


class JodohinSession(Base):
    __tablename__ = "jodohin_sessions"

    token = Column(String(64), primary_key=True)
    user_id = Column(Integer, ForeignKey("jodohin_users.id"), nullable=False)
    created_at = Column(String(30), nullable=False)
