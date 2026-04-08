from fastapi import APIRouter, Depends, Query
from rnet import BlockingClient, Impersonate
from sqlalchemy.orm import Session

from src.backend.db import get_db
from src.backend.models import EpMediaResponse, MediaResponse
from src.backend.service import MediaService

router = APIRouter(prefix="/media", tags=["media"])

crawler = BlockingClient(impersonate=Impersonate.Chrome133, resolver=["9.9.9.9"])


# @router.get("/movie/{mv_id}", response_model=MediaResponse)
# def get_movie_stream(
#     mv_id: int,
#     # server: str = Query(..., description="Server name"),
#     db: Session = Depends(get_db),
# ):
#     service = MediaService(db)

#     # server = "vidcloud"
#     server, result = service.get_movie_media(crawler, mv_id)

#     if result:
#         return MediaResponse(
#             meta={"mtv_id": mv_id, "server": server},
#             data={"stream": result[0], "subs": result[1], "referer": result[2]},
#         )
#     return MediaResponse(
#         meta={"mtv_id": mv_id, "server": server},
#         data={"stream": "", "subs": [], "referer": ""},
#     )


@router.get("/movie/{mv_id}", response_model=MediaResponse)
def get_movie_stream(
    mv_id: int,
    # server: str = Query(..., description="Server name"),
    db: Session = Depends(get_db),
):
    service = MediaService(db)

    # server = "vidcloud"
    server, result = service.get_movie_media(crawler, mv_id)

    if result[0]:
        return MediaResponse(
            meta={"mtv_id": mv_id, "server": server, "status": "success"},
            data={"stream": result[0], "subs": result[1], "referer": result[2]},
        )
    return MediaResponse(
        meta={"mtv_id": mv_id, "server": server, "status": "failed"},
        data={"stream": "", "subs": [], "referer": ""},
    )


@router.get("/episode/{ep_id}", response_model=EpMediaResponse)
def get_episode_stream(
    ep_id: int,
    # server: str = Query(..., description="Server name"),
    db: Session = Depends(get_db),
):
    service = MediaService(db)

    # server = "vidcloud"
    server, result = service.get_episode_media(crawler, ep_id)

    if result[0]:
        return EpMediaResponse(
            meta={"ep_id": ep_id, "server": server, "status": "success"},
            data={"stream": result[0], "subs": result[1], "referer": result[2]},
        )
    return EpMediaResponse(
        meta={"ep_id": ep_id, "server": server, "status": "failed"},
        data={"stream": "", "subs": [], "referer": ""},
    )
