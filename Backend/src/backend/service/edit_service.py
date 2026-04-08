from typing import List

from rnet import BlockingClient
from sqlalchemy.orm import Session

from src.backend.models import MTVObj, RequestObj
from src.backend.repos import (
    MTVRepository,
)

from .helpers import _fetch_details, _validate_MTVObj


class EditService:  # {
    def __init__(self, session: Session):
        self.session = session

    def toggle_favorite(self, mtv_id: int) -> MTVObj:
        mtv_repo = MTVRepository(self.session)

        fav = mtv_repo.toggle_favorite(mtv_id)

        return [_validate_MTVObj(fav)]

    def add_recommendeds(self, crawler: BlockingClient, data: str) -> List:
        mtv_repo = MTVRepository(self.session)
        data = data.split()
        username = data[0]
        ids = data[1::]

        recomms = []

        for id in ids:
            if not mtv_repo.get_by_id(int(id)):
                data = _fetch_details(crawler, id, username)
                # save to table
                new_item = mtv_repo.add_mtv_record(data)
                recomms.append(_validate_MTVObj(new_item))

        return recomms


# }
