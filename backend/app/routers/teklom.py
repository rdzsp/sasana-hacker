from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import schemas
from ..database import get_db
from ..models import NewsArticle

router = APIRouter(prefix="/api/labs/html-injection/teklom", tags=["teklom"])


@router.get("/news", response_model=list[schemas.NewsArticleOut])
def list_news(db: Session = Depends(get_db)):
    return db.query(NewsArticle).order_by(NewsArticle.date.desc()).all()


@router.get("/news/{article_id}", response_model=schemas.NewsArticleOut)
def get_news_article(article_id: int, db: Session = Depends(get_db)):
    article = db.query(NewsArticle).filter(NewsArticle.id == article_id).first()
    if article is None:
        raise HTTPException(status_code=404, detail="Article not found")
    return article


@router.get("/search", response_model=schemas.NewsSearchResult)
def search_news(q: str = "", db: Session = Depends(get_db)):
    query = db.query(NewsArticle)
    if q:
        like = f"%{q}%"
        query = query.filter(
            NewsArticle.title.ilike(like) | NewsArticle.summary.ilike(like)
        )
    results = query.order_by(NewsArticle.date.desc()).all()

    # Intentionally vulnerable: the raw, unsanitized search term is echoed back
    # as-is for the frontend to render as a "showing results for" banner. This
    # is the deliberate HTML Injection sink for the training lab.
    return schemas.NewsSearchResult(raw_query=q, count=len(results), results=results)
