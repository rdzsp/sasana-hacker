from sqlalchemy import Column, ForeignKey, Integer, String

from .lokerin_database import Base


class LokerinUser(Base):
    __tablename__ = "lokerin_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(200), nullable=False)
    password = Column(String(100), nullable=False)
    role = Column(String(20), nullable=False)  # "victim" | "attacker"


class LokerinSession(Base):
    __tablename__ = "lokerin_sessions"

    token = Column(String(64), primary_key=True)
    user_id = Column(Integer, ForeignKey("lokerin_users.id"), nullable=False)
    created_at = Column(String(30), nullable=False)


class LokerinJob(Base):
    __tablename__ = "lokerin_jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    company = Column(String(200), nullable=False)
    location = Column(String(100), nullable=False)
    salary_range = Column(String(100), nullable=False)
    date = Column(String(20), nullable=False)
