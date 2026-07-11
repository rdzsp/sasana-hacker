from sqlalchemy import Column, ForeignKey, Integer, String, Text

from .pirentest_database import Base


class PirentestUser(Base):
    __tablename__ = "pirentest_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(200), nullable=False)
    password = Column(String(100), nullable=False)
    role = Column(String(20), nullable=False)  # "victim" | "attacker"


class PirentestSession(Base):
    __tablename__ = "pirentest_sessions"

    token = Column(String(64), primary_key=True)
    user_id = Column(Integer, ForeignKey("pirentest_users.id"), nullable=False)
    created_at = Column(String(30), nullable=False)


class PirentestComment(Base):
    __tablename__ = "pirentest_comments"

    id = Column(Integer, primary_key=True, index=True)
    pin_id = Column(String(50), nullable=False, index=True)
    username = Column(String(50), nullable=False)
    body = Column(Text, nullable=False)
    created_at = Column(String(30), nullable=False)
