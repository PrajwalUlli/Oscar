from pydantic import BaseModel


class ScraperMeta(BaseModel):
    results: int
    max_pages: int
    current_page: int


class DBMeta(BaseModel):
    results: int


class MediaMeta(BaseModel):
    mtv_id: int
    server: str
    status: str


class EpMediaMeta(BaseModel):
    ep_id: int
    server: str
    status: str
