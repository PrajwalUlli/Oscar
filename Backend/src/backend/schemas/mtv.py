from sqlalchemy import Boolean, Column, Integer, String
from sqlalchemy.orm import relationship

from src.backend.db.base import Base


class MTVTable(Base):
    __tablename__ = "mtv"

    mtv_id = Column(Integer, primary_key=True, index=True)
    mtv_title = Column(String, nullable=False)
    mtv_type = Column(String, nullable=False)
    mtv_year = Column(Integer, nullable=True)
    mtv_runtime = Column(Integer, nullable=True)
    mtv_quality = Column(String, nullable=False)
    mtv_poster = Column(String, nullable=False)
    mtv_cover = Column(String, nullable=True)
    mtv_description = Column(String, nullable=True)
    mtv_isfav = Column(Boolean, default=False)
    mtv_recommended = Column(String, nullable=True)

    # Link back to,
    movie = relationship("MovieTable", back_populates="mtv")
    tv = relationship("TVTable", back_populates="mtv")
