from pydantic import BaseModel


class MTVObj(BaseModel):
    mtv_id: int
    mtv_title: str
    mtv_type: str
    mtv_quality: str
    mtv_poster: str
    mtv_cover: str = ""
    mtv_year: int = 0
    mtv_runtime: int = 0
    mtv_description: str = ""
    mtv_recommended: str = ""
    mtv_isfav: bool = False

    class Config:
        from_attributes = True


class TVObj(BaseModel):
    ss_id: int
    ss_no: str

    class Config:
        from_attributes = True


class EpObj(BaseModel):
    ep_id: int
    ep_no: str
    ep_title: str

    class Config:
        from_attributes = True


class MediaObj(BaseModel):
    stream: str
    subs: list
    referer: str
