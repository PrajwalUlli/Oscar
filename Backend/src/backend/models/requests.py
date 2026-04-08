from pydantic import BaseModel

from .mtv_structure import MTVObj


class RequestObj(BaseModel):
    data: MTVObj
