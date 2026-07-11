from sqlalchemy.orm import Session

from .xosial_safe_models import XosialSafeUser

USERS = [
    {
        "username": "victim",
        "email": "victim@xosial.id",
        "password": "victim123",
        "role": "victim",
        "bio": "Just here to vibe and share hot takes. 🌴",
    },
    {
        "username": "attacker",
        "email": "attacker@xosial.id",
        "password": "attacker123",
        "role": "attacker",
        "bio": "Professional lurker.",
    },
]


def seed_xosial_safe(db: Session) -> None:
    if db.query(XosialSafeUser).first() is None:
        for user in USERS:
            db.add(XosialSafeUser(**user))
        db.commit()
