from sqlalchemy.orm import Session

from src.backend.schemas import TVTable


class TVRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, mtv_id: int, ss_id: int):
        return (
            self.session.query(TVTable)
            .filter(TVTable.mtv_id == mtv_id, TVTable.ss_id == ss_id)
            .first()
        )

    def add_season_record(self, mtv_id: int, ss_id: int, ss_no: str):
        record = TVTable(ss_id=ss_id, mtv_id=mtv_id, ss_no=ss_no)
        try:
            self.session.add(record)
            self.session.commit()
            return record
        except Exception as e:
            self.session.rollback()
            raise e
