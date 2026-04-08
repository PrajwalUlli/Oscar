from typing import Optional

from rnet import BlockingClient
from sqlalchemy.orm import Session

from src.backend.repos import MTVRepository
from src.logic import Search, search_results_json

from .helpers import _validate_MTVObj


class SearchService:  # {
    def __init__(self, session: Optional[Session] = None):
        self.repo = MTVRepository(session)

    def search_db(self, q: str):
        clean_q = q.replace("-", " ")
        items = self.repo.search_by_title(clean_q)
        result = [_validate_MTVObj(item) for item in items]
        return result

    def search_fav(self):
        items = self.repo.fetch_fav()
        result = [_validate_MTVObj(item) for item in items]
        return result

    def search_scraper(self, crawler: BlockingClient, q: str, cast: bool, page: int):
        max_pages, html = Search(crawler, q, cast=cast, page=page)
        items = search_results_json(html)
        result = [_validate_MTVObj(item) for item in items]
        return max_pages, result

    def search_recommender(self, username: str):
        username = username.strip()
        items = self.repo.search_by_recommender(username)
        result = [_validate_MTVObj(item) for item in items]
        return result


# }
