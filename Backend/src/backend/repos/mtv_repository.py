from typing import List

from sqlalchemy.orm import Session

from src.backend.models import MTVObj, RequestObj
from src.backend.schemas import MTVTable


# MTV Table
class MTVRepository:  # {
    def __init__(self, db: Session):
        self.session = db

    def search_by_title(self, mtv_title: str) -> List[MTVTable]:
        if mtv_title == "*":
            return self.session.query(MTVTable).all()
        return (
            self.session.query(MTVTable)
            .filter(MTVTable.mtv_title.ilike(f"%{mtv_title}%"))
            .all()
        )

    def search_by_recommender(self, mtv_recommended: str):
        return (
            self.session.query(MTVTable)
            .filter(MTVTable.mtv_recommended.ilike(f"%{mtv_recommended}%"))
            .all()
        )

    def fetch_fav(self) -> List[MTVTable]:
        return self.session.query(MTVTable).filter(MTVTable.mtv_isfav.is_(True)).all()

    def get_by_id(self, mtv_id: int):
        return self.session.query(MTVTable).filter(MTVTable.mtv_id == mtv_id).first()

    def add_mtv_record(self, data: RequestObj):
        # Convert Pydantic model to SQLAlchemy ORM_Model
        record = MTVTable(
            mtv_id=data.mtv_id,
            mtv_title=data.mtv_title,
            mtv_type=data.mtv_type,
            mtv_quality=data.mtv_quality,
            mtv_poster=data.mtv_poster,
            mtv_year=data.mtv_year,
            mtv_runtime=data.mtv_runtime,
            mtv_description=data.mtv_description,
            mtv_cover=data.mtv_cover,
            mtv_recommended=data.mtv_recommended,
        )
        self.session.add(record)
        self.session.commit()
        self.session.refresh(record)  # Gets the mtv_id from the DB
        return record

    def toggle_favorite(self, mtv_id: int) -> MTVObj | None:
        record = self.session.query(MTVTable).filter(MTVTable.mtv_id == mtv_id).first()

        if not record:
            return None

        # Toggle boolean
        record.mtv_isfav = not record.mtv_isfav

        self.session.commit()
        self.session.refresh(record)

        return record


# }
