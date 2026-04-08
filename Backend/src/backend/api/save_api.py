from fastapi import APIRouter, Depends, Query
from rnet import BlockingClient, Impersonate
from sqlalchemy.orm import Session

from src.backend.db import get_db
from src.backend.models import DBResponse, EpisodesResponse, MTVObj, TVResponse
from src.backend.service import SaveService

router = APIRouter(prefix="/save", tags=["save"])

crawler = BlockingClient(impersonate=Impersonate.Chrome133, resolver=["9.9.9.9"])


@router.post("/details", response_model=DBResponse)
def save_mtv(
    mtv: MTVObj,
    isfetch: bool = Query(False, description="If true, fetch and save details"),
    db: Session = Depends(get_db),
):
    service = SaveService(db)

    isfetch = True
    result = service.add_record(crawler, mtv, isfetch)

    return DBResponse(
        meta={"results": len(result)},
        data=result,
    )


@router.get("/tv", response_model=TVResponse)
def save_tv(
    mtv_id: int,
    db: Session = Depends(get_db),
):
    service = SaveService(db)

    result = service.add_seasons(crawler, mtv_id)

    return TVResponse(
        meta={"results": len(result)},
        data=result,
    )


@router.get("/episodes", response_model=EpisodesResponse)
def save_episodes(
    ss_id: int,
    db: Session = Depends(get_db),
):
    service = SaveService(db)

    result = service.add_episodes(crawler, ss_id)

    return EpisodesResponse(
        meta={"results": len(result)},
        data=result,
    )
