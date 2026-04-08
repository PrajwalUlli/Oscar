from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from src.backend.db.base import Base


class EpisodesTable(Base):
    __tablename__ = "episodes"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    ep_title = Column(String, nullable=True)
    ep_id = Column(Integer, nullable=False)
    ep_no = Column(String, nullable=False)
    server1 = Column(String, nullable=True)
    server2 = Column(String, nullable=True)
    server3 = Column(String, nullable=True)

    # Foreign Key
    ss_id = Column(Integer, ForeignKey("tv.ss_id"), nullable=False)

    # Relationship to TV
    tv = relationship("TVTable", back_populates="episodes")
