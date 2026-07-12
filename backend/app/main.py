from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import (
    binzet_database,
    eksis_database,
    jodohin_database,
    pirentest_database,
    sematin_database,
    tiketin_database,
    ulasin_database,
    xosial_database,
    xosial_safe_database,
)
from .database import Base, SessionLocal, engine
from .binzet_seed import seed_binzet
from .eksis_seed import seed_eksis
from .jodohin_seed import seed_jodohin
from .pirentest_seed import seed_pirentest
from .sematin_seed import seed_sematin
from .tiketin_seed import seed_tiketin
from .ulasin_seed import seed_ulasin
from .xosial_seed import seed_xosial
from .xosial_safe_seed import seed_xosial_safe
from .routers import (
    binzet,
    eksis,
    jodohin,
    klikin,
    pirentest,
    sematin,
    teklom,
    tiketin,
    ulasin,
    xosial,
    xosial_safe,
)
from .seed import seed_news

app = FastAPI(title="SasanaHacker API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(teklom.router)
app.include_router(ulasin.router)
app.include_router(binzet.router)
app.include_router(klikin.router)
app.include_router(pirentest.router)
app.include_router(tiketin.router)
app.include_router(xosial.router)
app.include_router(xosial_safe.router)
app.include_router(eksis.router)
app.include_router(jodohin.router)
app.include_router(sematin.router)

# Every SQLite-backed lab this service owns, as (Base, engine, SessionLocal,
# seed_fn) tuples -- one shared list drives both the startup seeding below
# and POST /api/reset, so adding a new lab only means adding one entry here
# instead of keeping two hand-written blocks in sync.
LAB_DATABASES = [
    (Base, engine, SessionLocal, seed_news),
    (binzet_database.Base, binzet_database.engine, binzet_database.SessionLocal, seed_binzet),
    (pirentest_database.Base, pirentest_database.engine, pirentest_database.SessionLocal, seed_pirentest),
    (tiketin_database.Base, tiketin_database.engine, tiketin_database.SessionLocal, seed_tiketin),
    (xosial_database.Base, xosial_database.engine, xosial_database.SessionLocal, seed_xosial),
    (xosial_safe_database.Base, xosial_safe_database.engine, xosial_safe_database.SessionLocal, seed_xosial_safe),
    (eksis_database.Base, eksis_database.engine, eksis_database.SessionLocal, seed_eksis),
    (ulasin_database.Base, ulasin_database.engine, ulasin_database.SessionLocal, seed_ulasin),
    (jodohin_database.Base, jodohin_database.engine, jodohin_database.SessionLocal, seed_jodohin),
    (sematin_database.Base, sematin_database.engine, sematin_database.SessionLocal, seed_sematin),
]


def _seed_all(*, drop_first: bool) -> None:
    for base, lab_engine, session_local, seed_fn in LAB_DATABASES:
        if drop_first:
            base.metadata.drop_all(bind=lab_engine)
        base.metadata.create_all(bind=lab_engine)
        db = session_local()
        try:
            seed_fn(db)
        finally:
            db.close()


@app.on_event("startup")
def on_startup() -> None:
    _seed_all(drop_first=False)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/reset")
def reset_labs():
    # Drops and recreates every table in every lab database this service
    # owns, then reseeds from scratch -- the in-app equivalent of blowing
    # away the SQLite files and restarting the container. This also wipes
    # each lab's *_sessions table, so anyone logged into a lab gets signed
    # out and has to log back in with the freshly reseeded demo accounts.
    _seed_all(drop_first=True)
    return {"status": "reset"}
