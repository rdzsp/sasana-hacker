import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from .. import binzet_schemas as schemas
from ..binzet_database import get_db
from ..binzet_models import BinzetNewsArticle, BinzetSession, BinzetUser

router = APIRouter(prefix="/api/labs/reflected-xss/binzet", tags=["binzet"])

SESSION_COOKIE = "binzet_session"


def get_current_user(
    binzet_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
) -> BinzetUser:
    if binzet_session:
        session = db.query(BinzetSession).filter(BinzetSession.token == binzet_session).first()
        if session:
            user = db.query(BinzetUser).filter(BinzetUser.id == session.user_id).first()
            if user:
                return user
    raise HTTPException(status_code=401, detail="Not authenticated")


@router.post("/login", response_model=schemas.UserOut)
def login(payload: schemas.LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = (
        db.query(BinzetUser)
        .filter(BinzetUser.username == payload.username, BinzetUser.password == payload.password)
        .first()
    )
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = secrets.token_urlsafe(32)
    db.add(
        BinzetSession(
            token=token,
            user_id=user.id,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
    )
    db.commit()

    # Intentionally NOT HttpOnly: this lab's Reflected XSS is meant to show
    # that a script running in the victim's session can read the session
    # cookie directly via document.cookie. A production app should always
    # set httponly=True.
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
    binzet_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    if binzet_session:
        db.query(BinzetSession).filter(BinzetSession.token == binzet_session).delete()
        db.commit()
    response.delete_cookie(SESSION_COOKIE)
    return {"status": "logged out"}


@router.get("/me", response_model=schemas.UserOut)
def me(user: BinzetUser = Depends(get_current_user)):
    return user


@router.get("/news", response_model=list[schemas.NewsArticleOut])
def list_news(db: Session = Depends(get_db), _user: BinzetUser = Depends(get_current_user)):
    return db.query(BinzetNewsArticle).order_by(BinzetNewsArticle.date.desc()).all()


@router.get("/news/{article_id}", response_model=schemas.NewsArticleOut)
def get_news_article(
    article_id: int,
    db: Session = Depends(get_db),
    _user: BinzetUser = Depends(get_current_user),
):
    article = db.query(BinzetNewsArticle).filter(BinzetNewsArticle.id == article_id).first()
    if article is None:
        raise HTTPException(status_code=404, detail="Article not found")
    return article


@router.get("/search", response_model=schemas.NewsSearchResult)
def search_news(
    q: str = "",
    db: Session = Depends(get_db),
    _user: BinzetUser = Depends(get_current_user),
):
    query = db.query(BinzetNewsArticle)
    if q:
        like = f"%{q}%"
        query = query.filter(
            BinzetNewsArticle.title.ilike(like) | BinzetNewsArticle.summary.ilike(like)
        )
    results = query.order_by(BinzetNewsArticle.date.desc()).all()

    # Intentionally vulnerable, same sink pattern as the Teklom HTML
    # Injection lab — but this lab has no CSP, so injected event-handler
    # payloads (e.g. <img onerror=...>) actually execute in the victim's
    # authenticated session.
    return schemas.NewsSearchResult(raw_query=q, count=len(results), results=results)
