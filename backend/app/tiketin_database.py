from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Separate SQLite file/engine from every other lab, so this lab's
# users/sessions/tickets/comments are fully isolated.
SQLALCHEMY_DATABASE_URL = "sqlite:///./tiketin.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
