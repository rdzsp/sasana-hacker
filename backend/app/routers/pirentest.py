import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from .. import pirentest_schemas as schemas
from ..pirentest_database import get_db
from ..pirentest_models import PirentestComment, PirentestSession, PirentestUser

router = APIRouter(prefix="/api/labs/stored-xss/pirentest", tags=["pirentest"])

SESSION_COOKIE = "pirentest_session"


def get_current_user(
    pirentest_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
) -> PirentestUser:
    if pirentest_session:
        session = (
            db.query(PirentestSession)
            .filter(PirentestSession.token == pirentest_session)
            .first()
        )
        if session:
            user = db.query(PirentestUser).filter(PirentestUser.id == session.user_id).first()
            if user:
                return user
    raise HTTPException(status_code=401, detail="Not authenticated")


@router.post("/login", response_model=schemas.UserOut)
def login(payload: schemas.LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = (
        db.query(PirentestUser)
        .filter(
            PirentestUser.username == payload.username,
            PirentestUser.password == payload.password,
        )
        .first()
    )
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = secrets.token_urlsafe(32)
    db.add(
        PirentestSession(
            token=token,
            user_id=user.id,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
    )
    db.commit()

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
    pirentest_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    if pirentest_session:
        db.query(PirentestSession).filter(PirentestSession.token == pirentest_session).delete()
        db.commit()
    response.delete_cookie(SESSION_COOKIE)
    return {"status": "logged out"}


@router.get("/me", response_model=schemas.UserOut)
def me(user: PirentestUser = Depends(get_current_user)):
    return user


@router.get("/pins/{pin_id}/comments", response_model=list[schemas.CommentOut])
def list_comments(
    pin_id: str,
    db: Session = Depends(get_db),
    _user: PirentestUser = Depends(get_current_user),
):
    return (
        db.query(PirentestComment)
        .filter(PirentestComment.pin_id == pin_id)
        .order_by(PirentestComment.id.asc())
        .all()
    )


@router.post("/pins/{pin_id}/comments", response_model=schemas.CommentOut)
def create_comment(
    pin_id: str,
    payload: schemas.CommentCreate,
    db: Session = Depends(get_db),
    user: PirentestUser = Depends(get_current_user),
):
    # Intentionally vulnerable: the comment body is stored and later rendered
    # to every viewer of this pin with no sanitization or encoding — the
    # Stored XSS sink for this lab. No CSP is applied here either, so an
    # event-handler payload (e.g. <img onerror=...>) executes for whoever
    # views the comment next.
    comment = PirentestComment(
        pin_id=pin_id,
        username=user.username,
        body=payload.body,
        created_at=datetime.now(timezone.utc).isoformat(),
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment
