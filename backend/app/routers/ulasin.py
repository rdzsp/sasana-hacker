import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session

from .. import ulasin_schemas as schemas
from ..ulasin_database import get_db
from ..ulasin_models import UlasinReview, UlasinSession, UlasinUser

router = APIRouter(prefix="/api/labs/html-injection/ulasin", tags=["ulasin"])

SESSION_COOKIE = "ulasin_session"


def get_current_user(
    ulasin_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
) -> UlasinUser:
    if ulasin_session:
        session = db.query(UlasinSession).filter(UlasinSession.token == ulasin_session).first()
        if session:
            user = db.query(UlasinUser).filter(UlasinUser.id == session.user_id).first()
            if user:
                return user
    raise HTTPException(status_code=401, detail="Not authenticated")


@router.post("/login", response_model=schemas.UserOut)
def login(payload: schemas.LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = (
        db.query(UlasinUser)
        .filter(
            UlasinUser.username == payload.username,
            UlasinUser.password == payload.password,
        )
        .first()
    )
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = secrets.token_urlsafe(32)
    db.add(
        UlasinSession(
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
    ulasin_session: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    if ulasin_session:
        db.query(UlasinSession).filter(UlasinSession.token == ulasin_session).delete()
        db.commit()
    response.delete_cookie(SESSION_COOKIE)
    return {"status": "logged out"}


@router.get("/me", response_model=schemas.UserOut)
def me(user: UlasinUser = Depends(get_current_user)):
    return user


@router.get("/products/{product_id}/reviews", response_model=list[schemas.ReviewOut])
def list_reviews(
    product_id: str,
    db: Session = Depends(get_db),
    _user: UlasinUser = Depends(get_current_user),
):
    return (
        db.query(UlasinReview)
        .filter(UlasinReview.product_id == product_id)
        .order_by(UlasinReview.id.asc())
        .all()
    )


@router.post("/products/{product_id}/reviews", response_model=schemas.ReviewOut)
async def create_review(
    product_id: str,
    request: Request,
    db: Session = Depends(get_db),
    user: UlasinUser = Depends(get_current_user),
):
    # Intentionally vulnerable: the review body is stored verbatim and
    # rendered back to every (logged-in) visitor of this product page with
    # no encoding — the Stored HTML Injection sink for this lab. Unlike
    # Pirentest's Stored XSS lab, this one's layout applies a strict CSP
    # (script-src 'self', no unsafe-inline/unsafe-eval), so <script> tags
    # and inline event handlers in a review are blocked from executing —
    # only raw markup injection (<b>, <img>, <iframe>, fake review cards,
    # ...) is demonstrated here.
    #
    # Also intentionally missing: any Content-Type enforcement. The React
    # frontend always posts application/json, but this handler happily
    # accepts application/x-www-form-urlencoded (body=<payload>) too — which
    # is what lets a plain, JS-free, auto-submitting HTML <form> on an
    # attacker-controlled page post a review as the victim (CSRF), since the
    # session cookie is SameSite=Lax and rides along with the top-level POST.
    content_type = request.headers.get("content-type", "")
    if content_type.split(";")[0].strip() in (
        "application/x-www-form-urlencoded",
        "multipart/form-data",
    ):
        form = await request.form()
        body = form.get("body")
    else:
        data = await request.json()
        body = data.get("body")

    if not isinstance(body, str) or not body:
        raise HTTPException(status_code=422, detail="body is required")

    review = UlasinReview(
        product_id=product_id,
        reviewer_name=user.username,
        body=body,
        created_at=datetime.now(timezone.utc).isoformat(),
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return review
