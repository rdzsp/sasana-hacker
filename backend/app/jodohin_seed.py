from sqlalchemy.orm import Session

from .jodohin_models import JodohinUser

USERS = [
    {
        "username": "victim",
        "password": "victim123",
        "role": "victim",
        "bio": "Looking for someone who codes as much as they hike. Coffee dates only.",
        "age": 27,
        # Starts private on purpose: the lab's payoff is attacker looking up
        # "victim" and finding nothing, then looking again after the CSRF
        # payload flips this to "public" and the profile becomes visible.
        "visibility": "private",
    },
    {
        "username": "attacker",
        "password": "attacker123",
        "role": "attacker",
        "bio": "Just here to test the API, honestly.",
        "age": 30,
        "visibility": "public",
    },
]


def seed_jodohin(db: Session) -> None:
    if db.query(JodohinUser).first() is None:
        for user in USERS:
            db.add(JodohinUser(**user))
        db.commit()
