import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from .. import lokerin_schemas as schemas
from ..lokerin_database import get_db
from ..lokerin_models import LokerinJob, LokerinSession, LokerinUser

router = APIRouter(prefix="/api/labs/reflected-xss/lokerin", tags=["lokerin"])

SESSION_COOKIE = "lokerin_session"


def get_current_user(
    lokerin_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
) -> LokerinUser:
    if lokerin_session:
        session = db.query(LokerinSession).filter(LokerinSession.token == lokerin_session).first()
        if session:
            user = db.query(LokerinUser).filter(LokerinUser.id == session.user_id).first()
            if user:
                return user
    raise HTTPException(status_code=401, detail="Not authenticated")


@router.post("/login", response_model=schemas.UserOut)
def login(payload: schemas.LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = (
        db.query(LokerinUser)
        .filter(LokerinUser.username == payload.username, LokerinUser.password == payload.password)
        .first()
    )
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = secrets.token_urlsafe(32)
    db.add(
        LokerinSession(
            token=token,
            user_id=user.id,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
    )
    db.commit()

    # Intentionally NOT HttpOnly, same as Binzet: this lab's Reflected XSS is
    # meant to show that a script running in the victim's session can read
    # the session cookie directly via document.cookie.
    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        httponly=False,
        samesite="lax",
        max_age=8 * 60 * 60,
    )
    return user


@router.post("/logout")
def logout(
    response: Response,
    lokerin_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    if lokerin_session:
        db.query(LokerinSession).filter(LokerinSession.token == lokerin_session).delete()
        db.commit()
    response.delete_cookie(SESSION_COOKIE)
    return {"status": "logged out"}


@router.get("/me", response_model=schemas.UserOut)
def me(user: LokerinUser = Depends(get_current_user)):
    return user


@router.get("/jobs", response_model=list[schemas.JobOut])
def list_jobs(db: Session = Depends(get_db), _user: LokerinUser = Depends(get_current_user)):
    return db.query(LokerinJob).order_by(LokerinJob.id.asc()).all()


@router.post("/search", response_model=schemas.JobSearchResult)
def search_jobs(
    payload: schemas.SearchRequest,
    db: Session = Depends(get_db),
    _user: LokerinUser = Depends(get_current_user),
):
    q = payload.q
    query = db.query(LokerinJob)
    if q:
        like = f"%{q}%"
        query = query.filter(LokerinJob.title.ilike(like) | LokerinJob.company.ilike(like))
    results = query.order_by(LokerinJob.id.asc()).all()

    # Intentionally vulnerable, same sink pattern as Binzet's search — no
    # CSP here either, so injected event-handler payloads (e.g.
    # <img src=x onerror=...>) actually execute in the victim's
    # authenticated session. The difference from Binzet: q arrives in a POST
    # body instead of the URL, so it can't be delivered via a plain link —
    # an attacker needs a page that auto-submits a cross-origin POST form
    # (or fetch) to this endpoint while the victim's session cookie is
    # attached, then gets the victim to open it.
    return schemas.JobSearchResult(raw_query=q, count=len(results), results=results)
