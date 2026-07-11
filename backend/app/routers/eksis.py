import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, Cookie, Depends, Header, HTTPException, Response
from jinja2 import Template
from sqlalchemy.orm import Session

from .. import eksis_schemas as schemas
from ..eksis_database import get_db
from ..eksis_models import EksisSession, EksisUser

router = APIRouter(prefix="/api/labs/ssti/eksis", tags=["eksis"])

SESSION_COOKIE = "eksis_session"


def get_current_session(
    eksis_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
) -> EksisSession:
    if eksis_session:
        session = db.query(EksisSession).filter(EksisSession.token == eksis_session).first()
        if session:
            return session
    raise HTTPException(status_code=401, detail="Not authenticated")


def get_current_user(
    session: EksisSession = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> EksisUser:
    user = db.query(EksisUser).filter(EksisUser.id == session.user_id).first()
    if user is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user


def _user_out(user: EksisUser, session: EksisSession) -> schemas.UserOut:
    return schemas.UserOut(
        id=user.id,
        username=user.username,
        email=user.email,
        role=user.role,
        full_name=user.full_name,
        csrf_token=session.csrf_token,
    )


@router.post("/login", response_model=schemas.UserOut)
def login(payload: schemas.LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = (
        db.query(EksisUser)
        .filter(EksisUser.username == payload.username, EksisUser.password == payload.password)
        .first()
    )
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = secrets.token_urlsafe(32)
    csrf_token = secrets.token_urlsafe(32)
    session = EksisSession(
        token=token,
        user_id=user.id,
        created_at=datetime.now(timezone.utc).isoformat(),
        csrf_token=csrf_token,
    )
    db.add(session)
    db.commit()

    # Unlike the Xosial CSRF lab, this cookie is a normal, properly-defended
    # session cookie (SameSite=Lax). The real defense here is the CSRF
    # token below: it's only ever handed to the client in the JSON response
    # body (never placed in a cookie), and /profile requires it back via a
    # custom header — something a cross-site form or <img> tag has no way
    # to read or replicate, so CSRF on this endpoint is fixed.
    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        httponly=True,
        samesite="lax",
        max_age=8 * 60 * 60,
    )
    return _user_out(user, session)


@router.post("/logout")
def logout(
    response: Response,
    eksis_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    if eksis_session:
        db.query(EksisSession).filter(EksisSession.token == eksis_session).delete()
        db.commit()
    response.delete_cookie(SESSION_COOKIE)
    return {"status": "logged out"}


@router.get("/me", response_model=schemas.UserOut)
def me(
    user: EksisUser = Depends(get_current_user),
    session: EksisSession = Depends(get_current_session),
):
    return _user_out(user, session)


@router.post("/profile", response_model=schemas.UserOut)
def update_profile(
    payload: schemas.ProfileUpdateRequest,
    x_csrf_token: str | None = Header(default=None, alias="X-CSRF-Token"),
    db: Session = Depends(get_db),
    user: EksisUser = Depends(get_current_user),
    session: EksisSession = Depends(get_current_session),
):
    if not x_csrf_token or not secrets.compare_digest(x_csrf_token, session.csrf_token):
        raise HTTPException(status_code=403, detail="Invalid or missing CSRF token")

    # Intentionally NOT sanitized: full_name is stored as-is. It isn't a
    # vulnerability by itself here (it's HTML-escaped everywhere else this
    # app renders it) — the sink is /sidebar-greeting below.
    user.email = payload.email
    user.full_name = payload.full_name
    db.commit()
    db.refresh(user)
    return _user_out(user, session)


@router.get("/sidebar-greeting")
def sidebar_greeting(user: EksisUser = Depends(get_current_user)):
    # Intentionally vulnerable: full_name is spliced into the Jinja2
    # template SOURCE via an f-string, then that whole string is compiled
    # and rendered — classic Server-Side Template Injection, not just an
    # unescaped-output bug. A plain jinja2.Template() has no sandboxing, so
    # a payload like "{{ 7*7 }}" evaluates to 49, and gadgets reachable from
    # Jinja2's default globals (cycler, namespace, ...) lead to full remote
    # code execution on this server. The CSRF token on /profile does
    # nothing to stop this: an attacker doesn't need to forge a request as
    # someone else, they just set this payload on their own account, then
    # simply loading their own sidebar (this endpoint, fetched on every
    # protected page load) triggers the render.
    template_str = f"Welcome back, {user.full_name}!"
    rendered = Template(template_str).render()
    return {"html": rendered}


@router.get("/sidebar-greeting-safe")
def sidebar_greeting_safe(user: EksisUser = Depends(get_current_user)):
    # Fixed: the template SOURCE is now a fixed, trusted string
    # ("Welcome back, {{ name }}!") that never changes based on user input —
    # full_name is passed in as template *data* via .render(name=...)
    # instead. Jinja2 only evaluates {{ }} expressions that are already
    # part of the template it was given; a value substituted in as data is
    # just text, even if that text itself contains "{{ 7*7 }}" or template
    # syntax. Same DB, same user, same field — the only thing that changed
    # is how it's passed to Template().
    template = Template("Welcome back, {{ name }}!")
    rendered = template.render(name=user.full_name)
    return {"html": rendered}
