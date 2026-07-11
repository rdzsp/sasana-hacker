import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, Cookie, Depends, Form, HTTPException, Response
from sqlalchemy.orm import Session

from .. import xosial_schemas as schemas
from ..xosial_database import get_db
from ..xosial_models import XosialSession, XosialUser

router = APIRouter(prefix="/api/labs/csrf/xosial", tags=["xosial"])

SESSION_COOKIE = "xosial_session"


def get_current_user(
    xosial_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
) -> XosialUser:
    if xosial_session:
        session = db.query(XosialSession).filter(XosialSession.token == xosial_session).first()
        if session:
            user = db.query(XosialUser).filter(XosialUser.id == session.user_id).first()
            if user:
                return user
    raise HTTPException(status_code=401, detail="Not authenticated")


@router.post("/login", response_model=schemas.UserOut)
def login(payload: schemas.LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = (
        db.query(XosialUser)
        .filter(XosialUser.username == payload.username, XosialUser.password == payload.password)
        .first()
    )
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = secrets.token_urlsafe(32)
    db.add(
        XosialSession(
            token=token,
            user_id=user.id,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
    )
    db.commit()

    # Intentionally vulnerable to CSRF: httponly + secure only stop the
    # cookie from being *read* by script or sent over plain HTTP — neither
    # stops the browser from *attaching* it automatically to a request. By
    # also setting samesite="none" (instead of the "lax" default other labs
    # use), this cookie rides along even on a cross-site, top-level form
    # POST, and the /profile endpoint below performs no CSRF token check at
    # all. Together this makes a bare, JS-less auto-submitting HTML form on
    # any other origin enough to rewrite a logged-in victim's profile.
    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        httponly=True,
        secure=True,
        samesite="none",
        max_age=8 * 60 * 60,
    )
    return user


@router.post("/logout")
def logout(
    response: Response,
    xosial_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    if xosial_session:
        db.query(XosialSession).filter(XosialSession.token == xosial_session).delete()
        db.commit()
    response.delete_cookie(SESSION_COOKIE)
    return {"status": "logged out"}


@router.get("/me", response_model=schemas.UserOut)
def me(user: XosialUser = Depends(get_current_user)):
    return user


@router.post("/profile", response_model=schemas.UserOut)
def update_profile(
    email: str = Form(...),
    bio: str = Form(...),
    db: Session = Depends(get_db),
    user: XosialUser = Depends(get_current_user),
):
    # Intentionally vulnerable: this is the CSRF sink. It's a plain
    # form-encoded POST (no JSON body, no custom header) authenticated
    # purely by the ambient session cookie above — no anti-CSRF token is
    # issued at login or required here, so any page the victim's browser
    # visits can silently submit this exact form on their behalf.
    user.email = email
    user.bio = bio
    db.commit()
    db.refresh(user)
    return user
