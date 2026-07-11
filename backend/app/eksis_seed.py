from sqlalchemy.orm import Session

from .eksis_models import EksisUser

USERS = [
    {
        "username": "budi",
        "email": "budi@eksis.id",
        "password": "budi123",
        "role": "member",
        "full_name": "Budi Santoso",
    },
]


def seed_eksis(db: Session) -> None:
    if db.query(EksisUser).first() is None:
        for user in USERS:
            db.add(EksisUser(**user))
        db.commit()
