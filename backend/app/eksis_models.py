from sqlalchemy import Column, ForeignKey, Integer, String

from .eksis_database import Base


class EksisUser(Base):
    __tablename__ = "eksis_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(200), nullable=False)
    password = Column(String(100), nullable=False)
    role = Column(String(20), nullable=False)
    full_name = Column(String(100), nullable=False, default="")


class EksisSession(Base):
    __tablename__ = "eksis_sessions"

    token = Column(String(64), primary_key=True)
    user_id = Column(Integer, ForeignKey("eksis_users.id"), nullable=False)
    created_at = Column(String(30), nullable=False)
    csrf_token = Column(String(64), nullable=False)
