from sqlalchemy.orm import Session

from .sematin_models import SematinUser

USERS = [
    {
        "username": "victim",
        "email": "victim@sematin.id",
        "password": "victim123",
        "role": "victim",
        "full_name": "Victim User",
        "bio": "Just pinning things I like.",
    },
    {
        "username": "attacker",
        "email": "attacker@sematin.id",
        "password": "attacker123",
        "role": "attacker",
        "full_name": "Attacker User",
        "bio": "Here to test the API, honestly.",
    },
]


def seed_sematin(db: Session) -> None:
    if db.query(SematinUser).first() is None:
        for user in USERS:
            db.add(SematinUser(**user))
        db.commit()
