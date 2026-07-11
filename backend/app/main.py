from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import (
    binzet_database,
    eksis_database,
    jodohin_database,
    lokerin_database,
    pirentest_database,
    tiketin_database,
    ulasin_database,
    xosial_database,
    xosial_safe_database,
)
from .database import Base, SessionLocal, engine
from .binzet_seed import seed_binzet
from .eksis_seed import seed_eksis
from .jodohin_seed import seed_jodohin
from .lokerin_seed import seed_lokerin
from .pirentest_seed import seed_pirentest
from .tiketin_seed import seed_tiketin
from .ulasin_seed import seed_ulasin
from .xosial_seed import seed_xosial
from .xosial_safe_seed import seed_xosial_safe
from .routers import binzet, eksis, jodohin, klikin, lokerin, pirentest, teklom, tiketin, ulasin, xosial, xosial_safe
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
app.include_router(lokerin.router)
app.include_router(klikin.router)
app.include_router(pirentest.router)
app.include_router(tiketin.router)
app.include_router(xosial.router)
app.include_router(xosial_safe.router)
app.include_router(eksis.router)
app.include_router(jodohin.router)


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_news(db)
    finally:
        db.close()

    binzet_database.Base.metadata.create_all(bind=binzet_database.engine)
    binzet_db = binzet_database.SessionLocal()
    try:
        seed_binzet(binzet_db)
    finally:
        binzet_db.close()

    pirentest_database.Base.metadata.create_all(bind=pirentest_database.engine)
    pirentest_db = pirentest_database.SessionLocal()
    try:
        seed_pirentest(pirentest_db)
    finally:
        pirentest_db.close()

    tiketin_database.Base.metadata.create_all(bind=tiketin_database.engine)
    tiketin_db = tiketin_database.SessionLocal()
    try:
        seed_tiketin(tiketin_db)
    finally:
        tiketin_db.close()

    xosial_database.Base.metadata.create_all(bind=xosial_database.engine)
    xosial_db = xosial_database.SessionLocal()
    try:
        seed_xosial(xosial_db)
    finally:
        xosial_db.close()

    xosial_safe_database.Base.metadata.create_all(bind=xosial_safe_database.engine)
    xosial_safe_db = xosial_safe_database.SessionLocal()
    try:
        seed_xosial_safe(xosial_safe_db)
    finally:
        xosial_safe_db.close()

    eksis_database.Base.metadata.create_all(bind=eksis_database.engine)
    eksis_db = eksis_database.SessionLocal()
    try:
        seed_eksis(eksis_db)
    finally:
        eksis_db.close()

    ulasin_database.Base.metadata.create_all(bind=ulasin_database.engine)
    ulasin_db = ulasin_database.SessionLocal()
    try:
        seed_ulasin(ulasin_db)
    finally:
        ulasin_db.close()

    lokerin_database.Base.metadata.create_all(bind=lokerin_database.engine)
    lokerin_db = lokerin_database.SessionLocal()
    try:
        seed_lokerin(lokerin_db)
    finally:
        lokerin_db.close()

    jodohin_database.Base.metadata.create_all(bind=jodohin_database.engine)
    jodohin_db = jodohin_database.SessionLocal()
    try:
        seed_jodohin(jodohin_db)
    finally:
        jodohin_db.close()


@app.get("/api/health")
def health():
    return {"status": "ok"}
