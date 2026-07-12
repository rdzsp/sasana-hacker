import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from .. import sematin_schemas as schemas
from ..sematin_database import get_db
from ..sematin_models import SematinComment, SematinSession, SematinUser

router = APIRouter(prefix="/api/labs/stored-xss/sematin", tags=["sematin"])

SESSION_COOKIE = "sematin_session"


def get_current_user(
    sematin_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
) -> SematinUser:
    if sematin_session:
        session = (
            db.query(SematinSession)
            .filter(SematinSession.token == sematin_session)
            .first()
        )
        if session:
            user = db.query(SematinUser).filter(SematinUser.id == session.user_id).first()
            if user:
                return user
    raise HTTPException(status_code=401, detail="Not authenticated")


@router.post("/login", response_model=schemas.UserOut)
def login(payload: schemas.LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = (
        db.query(SematinUser)
        .filter(
            SematinUser.username == payload.username,
            SematinUser.password == payload.password,
        )
        .first()
    )
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = secrets.token_urlsafe(32)
    db.add(
        SematinSession(
            token=token,
            user_id=user.id,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
    )
    db.commit()

    # Unlike Pirentest's cookie (httponly=False, so that lab can demonstrate
    # classic document.cookie exfiltration), this one is properly locked
    # down: httponly=True *and* secure=True. That's the point of this
    # second lab -- neither flag matters for the /profile sink below. An
    # XSS payload doesn't need to read the cookie's value at all; it just
    # needs to run fetch()/XHR *inside the victim's own authenticated tab*,
    # where the browser attaches the cookie automatically regardless of
    # httponly. Stored XSS is still a full account-takeover primitive even
    # when cookie theft is off the table.
    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=8 * 60 * 60,
    )
    return user


@router.post("/logout")
def logout(
    response: Response,
    sematin_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    if sematin_session:
        db.query(SematinSession).filter(SematinSession.token == sematin_session).delete()
        db.commit()
    response.delete_cookie(SESSION_COOKIE)
    return {"status": "logged out"}


@router.get("/me", response_model=schemas.UserOut)
def me(user: SematinUser = Depends(get_current_user)):
    return user


@router.get("/pins/{pin_id}/comments", response_model=list[schemas.CommentOut])
def list_comments(
    pin_id: str,
    db: Session = Depends(get_db),
    _user: SematinUser = Depends(get_current_user),
):
    return (
        db.query(SematinComment)
        .filter(SematinComment.pin_id == pin_id)
        .order_by(SematinComment.id.asc())
        .all()
    )


@router.post("/pins/{pin_id}/comments", response_model=schemas.CommentOut)
def create_comment(
    pin_id: str,
    payload: schemas.CommentCreate,
    db: Session = Depends(get_db),
    user: SematinUser = Depends(get_current_user),
):
    # Same Stored XSS sink as Pirentest: the comment body is stored and
    # later rendered to every viewer of this pin with no sanitization or
    # encoding, and this lab has no CSP either.
    comment = SematinComment(
        pin_id=pin_id,
        username=user.username,
        body=payload.body,
        created_at=datetime.now(timezone.utc).isoformat(),
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


@router.put("/profile", response_model=schemas.UserOut)
def update_profile(
    payload: schemas.ProfileUpdate,
    db: Session = Depends(get_db),
    user: SematinUser = Depends(get_current_user),
):
    # Intentionally vulnerable, and the whole point of this second lab:
    # authenticated purely by the ambient session cookie, no anti-CSRF
    # token and no confirmation step anywhere. This route isn't reachable
    # cross-site (JSON body, and the cookie isn't samesite=none), but it
    # doesn't need to be -- a Stored XSS payload sitting in a comment runs
    # same-origin, inside the victim's own already-authenticated tab, so
    # `fetch('/profile', { method: 'PUT', credentials: 'include', ... })`
    # just works. That's the chaining this lab demonstrates: Stored XSS ->
    # silently overwrite the victim's profile, no cookie theft required.
    user.full_name = payload.full_name
    user.bio = payload.bio
    db.commit()
    db.refresh(user)
    return user
