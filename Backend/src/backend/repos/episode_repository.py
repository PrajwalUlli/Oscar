from sqlalchemy.orm import Session

from src.backend.schemas import EpisodesTable


class EpisodesRepository:  # {
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, ss_id: int, ep_id: int):
        return (
            self.session.query(EpisodesTable)
            .filter(EpisodesTable.ss_id == ss_id, EpisodesTable.ep_id == ep_id)
            .first()
        )

    def get_by_epid(self, ep_id: int):
        return (
            self.session.query(EpisodesTable)
            .filter(EpisodesTable.ep_id == ep_id)
            .first()
        )

    def add_episode_record(self, ss_id: int, ep_id: int, ep_no: str, ep_title: str):
        record = EpisodesTable(ss_id=ss_id, ep_id=ep_id, ep_no=ep_no, ep_title=ep_title)
        try:
            self.session.add(record)
            self.session.commit()
            return record
        except Exception as e:
            self.session.rollback()
            raise e

    def add_episode_servers(self, ep_id: int, server1: str, server2: str, server3: str):
        existing_record = self.get_by_epid(ep_id)

        if not existing_record:
            raise ValueError(f"Episode with id {ep_id} not found")

        try:
            existing_record.server1 = server1
            existing_record.server2 = server2
            existing_record.server3 = server3

            self.session.commit()
            self.session.refresh(existing_record)

            # return existing_record

        except Exception as e:
            self.session.rollback()
            raise e


# }
