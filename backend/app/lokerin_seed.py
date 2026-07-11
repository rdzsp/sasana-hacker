from sqlalchemy.orm import Session

from .lokerin_models import LokerinJob, LokerinUser

USERS = [
    {
        "username": "victim",
        "email": "victim@lokerin.id",
        "password": "victim123",
        "role": "victim",
    },
    {
        "username": "attacker",
        "email": "attacker@lokerin.id",
        "password": "attacker123",
        "role": "attacker",
    },
]

JOBS = [
    {
        "title": "Backend Engineer (Python)",
        "company": "Teklom",
        "location": "Jakarta Selatan",
        "salary_range": "Rp 12jt - Rp 20jt",
        "date": "2026-06-18",
    },
    {
        "title": "Frontend Developer (React)",
        "company": "Binzet",
        "location": "Bandung",
        "salary_range": "Rp 9jt - Rp 15jt",
        "date": "2026-06-10",
    },
    {
        "title": "Product Designer",
        "company": "Ulasin",
        "location": "Remote",
        "salary_range": "Rp 8jt - Rp 14jt",
        "date": "2026-05-30",
    },
    {
        "title": "DevOps Engineer",
        "company": "Xosial",
        "location": "Surabaya",
        "salary_range": "Rp 13jt - Rp 22jt",
        "date": "2026-05-22",
    },
    {
        "title": "QA Engineer",
        "company": "Pirentest",
        "location": "Jakarta Pusat",
        "salary_range": "Rp 7jt - Rp 12jt",
        "date": "2026-05-05",
    },
]


def seed_lokerin(db: Session) -> None:
    if db.query(LokerinUser).first() is None:
        for user in USERS:
            db.add(LokerinUser(**user))
        db.commit()

    if db.query(LokerinJob).first() is None:
        for job in JOBS:
            db.add(LokerinJob(**job))
        db.commit()
