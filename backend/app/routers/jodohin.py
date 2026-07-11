import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from .. import jodohin_schemas as schemas
from ..jodohin_database import get_db
from ..jodohin_models import JodohinSession, JodohinUser

router = APIRouter(prefix="/api/labs/csrf/jodohin", tags=["jodohin"])

SESSION_COOKIE = "jodohin_session"


def get_current_user(
    jodohin_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
) -> JodohinUser:
    if jodohin_session:
        session = db.query(JodohinSession).filter(JodohinSession.token == jodohin_session).first()
        if session:
            user = db.query(JodohinUser).filter(JodohinUser.id == session.user_id).first()
            if user:
                return user
    raise HTTPException(status_code=401, detail="Not authenticated")


@router.post("/login", response_model=schemas.UserOut)
def login(payload: schemas.LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = (
        db.query(JodohinUser)
        .filter(JodohinUser.username == payload.username, JodohinUser.password == payload.password)
        .first()
    )
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = secrets.token_urlsafe(32)
    db.add(
        JodohinSession(
            token=token,
            user_id=user.id,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
    )
    db.commit()

    # Unlike Xosial's cookie (samesite="none"), this one uses samesite="lax"
    # -- the setting security guides recommend as a CSRF mitigation. It IS
    # one, for POST/PUT/DELETE: browsers withhold Lax cookies on cross-site
    # subresource requests and cross-site form submissions. But Lax carves
    # out an exception for top-level, "safe" (GET) navigations -- a plain
    # link the victim clicks, or a page that does `window.location = ...`,
    # still rides in with this cookie attached. The /profile/visibility
    # endpoint below is the bug that exception exposes: a state change
    # wired to GET.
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
    jodohin_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    if jodohin_session:
        db.query(JodohinSession).filter(JodohinSession.token == jodohin_session).delete()
        db.commit()
    response.delete_cookie(SESSION_COOKIE)
    return {"status": "logged out"}


@router.get("/me", response_model=schemas.UserOut)
def me(user: JodohinUser = Depends(get_current_user)):
    return user


@router.get("/profile/visibility", response_model=schemas.UserOut)
def set_visibility(
    visibility: str,
    db: Session = Depends(get_db),
    user: JodohinUser = Depends(get_current_user),
):
    # Intentionally vulnerable: this is the CSRF sink, and the bug is the
    # method itself. Toggling visibility reads and writes state, so it
    # should never have been a GET -- but it was wired up as one (probably
    # so the frontend button could just be a plain link), authenticated
    # purely by the ambient session cookie above, with no CSRF token check
    # anywhere. See the samesite="lax" comment on /login for why that
    # cookie setting doesn't save a GET-based sink like this one.
    if visibility not in ("public", "private"):
        raise HTTPException(status_code=400, detail="visibility must be 'public' or 'private'")
    user.visibility = visibility
    db.commit()
    db.refresh(user)
    return user


@router.get("/profiles/{username}", response_model=schemas.PublicProfileOut)
def view_profile(
    username: str,
    db: Session = Depends(get_db),
    viewer: JodohinUser = Depends(get_current_user),
):
    target = db.query(JodohinUser).filter(JodohinUser.username == username).first()

    # This is the payoff that makes the CSRF bug above observable: a private
    # profile simply doesn't exist as far as any other logged-in user is
    # concerned (404, same as a nonexistent username -- no "this is private"
    # leak). Log in as attacker and look up "victim": nothing. Then, as
    # victim, hit /profile/visibility?visibility=public via a bare GET (the
    # CSRF payload) and look up "victim" again as attacker -- now visible.
    if target is None or (target.visibility == "private" and target.id != viewer.id):
        raise HTTPException(status_code=404, detail="Profile not found")
    return target
