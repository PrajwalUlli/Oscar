from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from src.backend.db.base import Base


class TVTable(Base):
    __tablename__ = "tv"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    ss_id = Column(Integer, nullable=False)
    ss_no = Column(String, nullable=False)

    # Foreign Key
    mtv_id = Column(Integer, ForeignKey("mtv.mtv_id"))

    # Link back to,
    mtv = relationship(
        "MTVTable", back_populates="tv"
    )  # , cascade="all, delete-orphan"
    episodes = relationship(
        "EpisodesTable", back_populates="tv", cascade="all, delete-orphan"
    )
