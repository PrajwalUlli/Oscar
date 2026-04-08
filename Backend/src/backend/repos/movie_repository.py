from sqlalchemy.orm import Session

from src.backend.schemas import MovieTable


class MovieRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, mtv_id: int):
        result = (
            self.session.query(
                MovieTable.server1, MovieTable.server2, MovieTable.server3
            )
            .filter(MovieTable.mtv_id == mtv_id)
            .first()
        )

        return result if result else None

    def add_movie_record(self, mtv_id: int, server1: str, server2: str, server3: str):
        db_movie = MovieTable(
            mtv_id=mtv_id, server1=server1, server2=server2, server3=server3
        )
        try:
            self.session.add(db_movie)
            self.session.commit()
        except Exception as e:
            self.session.rollback()
            raise e
