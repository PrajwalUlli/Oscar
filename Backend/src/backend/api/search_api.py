from fastapi import APIRouter, Depends, Query
from rnet import BlockingClient, Impersonate
from sqlalchemy.orm import Session

from src.backend.db import get_db
from src.backend.models import DBResponse, ScraperResponse
from src.backend.service import SearchService

router = APIRouter(prefix="/search", tags=["search"])


@router.get("/scraper", response_model=ScraperResponse)
def search_scraper(
    q: str = Query(..., description="The search keyword"),
    cast: bool = Query(
        False, description="If true, fetches for actor's movies and shows"
    ),
    page: int = Query(1, ge=1, description="Page number, must be 1 or greater"),
):  # {
    service = SearchService()

    crawler = BlockingClient(impersonate=Impersonate.Chrome133, resolver=["9.9.9.9"])

    _maxpages, results = service.search_scraper(crawler, q, cast, page)

    return ScraperResponse(
        meta={"results": len(results), "max_pages": _maxpages, "current_page": page},
        data=results,
    )


# }


@router.get("/db", response_model=DBResponse)
def search_db(
    q: str = Query(..., description="The search keyword"),
    db: Session = Depends(get_db),
):  # {
    service = SearchService(db)

    results = service.search_db(q)

    return DBResponse(
        meta={"results": len(results)},
        data=results,
    )


# }


@router.get("/db/fav", response_model=DBResponse)
def search_db_fav(
    db: Session = Depends(get_db),
):  # {
    service = SearchService(db)

    results = service.search_fav()

    return DBResponse(
        meta={"results": len(results)},
        data=results,
    )


# }


@router.get("/db/recomm", response_model=DBResponse)
def search_db_recomms(
    q: str = Query(..., description="The search keyword"),
    db: Session = Depends(get_db),
):  # {
    service = SearchService(db)

    results = service.search_recommender(q)

    return DBResponse(
        meta={"results": len(results)},
        data=results,
    )


# }
