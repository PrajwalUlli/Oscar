from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from src.backend.db import Base


class MovieTable(Base):
    __tablename__ = "movies"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    server1 = Column(String, nullable=False)
    server2 = Column(String, nullable=False)
    server3 = Column(String, nullable=False)

    # Foreign Key
    mtv_id = Column(Integer, ForeignKey("mtv.mtv_id"))

    # Link back to MTV records
    mtv = relationship(
        "MTVTable", back_populates="movie"
    )  # , cascade="all, delete-orphan"
