from sqlalchemy import Column, ForeignKey, Integer, String, Text

from .tiketin_database import Base


class TiketinUser(Base):
    __tablename__ = "tiketin_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(100), nullable=False)
    display_name = Column(String(100), nullable=False)
    role = Column(String(20), nullable=False)  # "customer" | "admin"


class TiketinSession(Base):
    __tablename__ = "tiketin_sessions"

    token = Column(String(64), primary_key=True)
    user_id = Column(Integer, ForeignKey("tiketin_users.id"), nullable=False)
    created_at = Column(String(30), nullable=False)


class TiketinTicket(Base):
    __tablename__ = "tiketin_tickets"

    id = Column(Integer, primary_key=True, index=True)
    customer_username = Column(String(50), nullable=False, index=True)
    customer_display_name = Column(String(100), nullable=False)
    subject = Column(String(200), nullable=False)
    status = Column(String(20), nullable=False)
    created_at = Column(String(30), nullable=False)


class TiketinComment(Base):
    __tablename__ = "tiketin_comments"

    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tiketin_tickets.id"), nullable=False, index=True)
    author_username = Column(String(50), nullable=False)
    author_role = Column(String(20), nullable=False)
    body = Column(Text, nullable=False)
    created_at = Column(String(30), nullable=False)
