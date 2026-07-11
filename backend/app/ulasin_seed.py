from sqlalchemy.orm import Session

from .ulasin_models import UlasinUser

USERS = [
    {
        "username": "victim",
        "email": "victim@ulasin.id",
        "password": "victim123",
        "role": "victim",
    },
    {
        "username": "attacker",
        "email": "attacker@ulasin.id",
        "password": "attacker123",
        "role": "attacker",
    },
]


def seed_ulasin(db: Session) -> None:
    if db.query(UlasinUser).first() is None:
        for user in USERS:
            db.add(UlasinUser(**user))
        db.commit()
