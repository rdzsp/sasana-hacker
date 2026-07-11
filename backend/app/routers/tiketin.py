import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from .. import tiketin_schemas as schemas
from ..tiketin_database import get_db
from ..tiketin_models import TiketinComment, TiketinSession, TiketinTicket, TiketinUser

router = APIRouter(prefix="/api/labs/blind-xss/tiketin", tags=["tiketin"])

SESSION_COOKIE = "tiketin_session"


def get_current_user(
    tiketin_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
) -> TiketinUser:
    if tiketin_session:
        session = (
            db.query(TiketinSession).filter(TiketinSession.token == tiketin_session).first()
        )
        if session:
            user = db.query(TiketinUser).filter(TiketinUser.id == session.user_id).first()
            if user:
                return user
    raise HTTPException(status_code=401, detail="Not authenticated")


def _get_ticket_or_403(ticket_id: int, user: TiketinUser, db: Session) -> TiketinTicket:
    ticket = db.query(TiketinTicket).filter(TiketinTicket.id == ticket_id).first()
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if user.role == "customer" and ticket.customer_username != user.username:
        raise HTTPException(status_code=403, detail="Not allowed to view this ticket")
    return ticket


@router.post("/login", response_model=schemas.UserOut)
def login(payload: schemas.LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = (
        db.query(TiketinUser)
        .filter(
            TiketinUser.username == payload.username,
            TiketinUser.password == payload.password,
        )
        .first()
    )
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = secrets.token_urlsafe(32)
    db.add(
        TiketinSession(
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
    tiketin_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    if tiketin_session:
        db.query(TiketinSession).filter(TiketinSession.token == tiketin_session).delete()
        db.commit()
    response.delete_cookie(SESSION_COOKIE)
    return {"status": "logged out"}


@router.get("/me", response_model=schemas.UserOut)
def me(user: TiketinUser = Depends(get_current_user)):
    return user


@router.get("/tickets", response_model=list[schemas.TicketOut])
def list_tickets(
    db: Session = Depends(get_db),
    user: TiketinUser = Depends(get_current_user),
):
    query = db.query(TiketinTicket)
    if user.role == "customer":
        query = query.filter(TiketinTicket.customer_username == user.username)
    return query.order_by(TiketinTicket.id.asc()).all()


@router.get("/tickets/{ticket_id}", response_model=schemas.TicketOut)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    user: TiketinUser = Depends(get_current_user),
):
    return _get_ticket_or_403(ticket_id, user, db)


@router.get("/tickets/{ticket_id}/comments", response_model=list[schemas.CommentOut])
def list_comments(
    ticket_id: int,
    db: Session = Depends(get_db),
    user: TiketinUser = Depends(get_current_user),
):
    _get_ticket_or_403(ticket_id, user, db)
    return (
        db.query(TiketinComment)
        .filter(TiketinComment.ticket_id == ticket_id)
        .order_by(TiketinComment.id.asc())
        .all()
    )


@router.post("/tickets/{ticket_id}/comments", response_model=schemas.CommentOut)
def create_comment(
    ticket_id: int,
    payload: schemas.CommentCreate,
    db: Session = Depends(get_db),
    user: TiketinUser = Depends(get_current_user),
):
    _get_ticket_or_403(ticket_id, user, db)

    # Intentionally vulnerable, "blind" style: the comment body is stored
    # exactly as submitted, with no sanitization at write time. The customer
    # side later renders this safely (escaped text + strict CSP), so the
    # submitter never sees their own payload fire — but the admin side
    # renders it unsanitized with no CSP, so it executes for whoever on the
    # support team opens the ticket next.
    comment = TiketinComment(
        ticket_id=ticket_id,
        author_username=user.username,
        author_role=user.role,
        body=payload.body,
        created_at=datetime.now(timezone.utc).isoformat(),
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment
