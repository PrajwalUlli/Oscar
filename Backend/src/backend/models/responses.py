from typing import List

from pydantic import BaseModel

from .metas import DBMeta, EpMediaMeta, MediaMeta, ScraperMeta
from .mtv_structure import EpObj, MediaObj, MTVObj, TVObj


class ScraperResponse(BaseModel):
    meta: ScraperMeta
    data: List[MTVObj]


class DBResponse(BaseModel):
    meta: DBMeta
    data: List[MTVObj]


class MediaResponse(BaseModel):
    meta: MediaMeta
    data: MediaObj


class EpMediaResponse(BaseModel):
    meta: EpMediaMeta
    data: MediaObj


class TVResponse(BaseModel):
    meta: DBMeta
    data: List[TVObj]


class EpisodesResponse(BaseModel):
    meta: DBMeta
    data: List[EpObj]
