import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, Cookie, Depends, Form, HTTPException, Response
from sqlalchemy.orm import Session

from .. import xosial_safe_schemas as schemas
from ..xosial_safe_database import get_db
from ..xosial_safe_models import XosialSafeSession, XosialSafeUser

router = APIRouter(prefix="/api/labs/csrf/xosial-safe", tags=["xosial-safe"])

SESSION_COOKIE = "xosial_safe_session"


def get_current_user(
    xosial_safe_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
) -> XosialSafeUser:
    if xosial_safe_session:
        session = (
            db.query(XosialSafeSession)
            .filter(XosialSafeSession.token == xosial_safe_session)
            .first()
        )
        if session:
            user = db.query(XosialSafeUser).filter(XosialSafeUser.id == session.user_id).first()
            if user:
                return user
    raise HTTPException(status_code=401, detail="Not authenticated")


@router.post("/login", response_model=schemas.UserOut)
def login(payload: schemas.LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = (
        db.query(XosialSafeUser)
        .filter(
            XosialSafeUser.username == payload.username,
            XosialSafeUser.password == payload.password,
        )
        .first()
    )
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = secrets.token_urlsafe(32)
    db.add(
        XosialSafeSession(
            token=token,
            user_id=user.id,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
    )
    db.commit()

    # Fixed: the ONLY change from the vulnerable xosial.py is samesite="lax"
    # instead of "none" — httponly, secure, and the still-missing CSRF-token
    # check on /profile below are left exactly as-is, on purpose. SameSite=Lax
    # withholds this cookie on cross-site requests that aren't a top-level
    # GET navigation, which is exactly what blocks the classic auto-submitting
    # cross-site <form method="POST"> CSRF PoC this lab's vulnerable twin
    # demonstrates — without needing an anti-CSRF token at all.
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
    xosial_safe_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    if xosial_safe_session:
        db.query(XosialSafeSession).filter(XosialSafeSession.token == xosial_safe_session).delete()
        db.commit()
    response.delete_cookie(SESSION_COOKIE)
    return {"status": "logged out"}


@router.get("/me", response_model=schemas.UserOut)
def me(user: XosialSafeUser = Depends(get_current_user)):
    return user


@router.post("/profile", response_model=schemas.UserOut)
def update_profile(
    email: str = Form(...),
    bio: str = Form(...),
    db: Session = Depends(get_db),
    user: XosialSafeUser = Depends(get_current_user),
):
    # Still no CSRF token check here, on purpose — the point of this lab is
    # to show that SameSite=Lax alone is enough to stop the specific
    # cross-site form-POST attack the vulnerable Xosial lab demonstrates.
    user.email = email
    user.bio = bio
    db.commit()
    db.refresh(user)
    return user
