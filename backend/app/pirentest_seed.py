from sqlalchemy.orm import Session

from .pirentest_models import PirentestUser

USERS = [
    {
        "username": "victim",
        "email": "victim@pirentest.id",
        "password": "victim123",
        "role": "victim",
    },
    {
        "username": "attacker",
        "email": "attacker@pirentest.id",
        "password": "attacker123",
        "role": "attacker",
    },
]


def seed_pirentest(db: Session) -> None:
    if db.query(PirentestUser).first() is None:
        for user in USERS:
            db.add(PirentestUser(**user))
        db.commit()
