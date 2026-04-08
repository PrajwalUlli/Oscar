from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.backend.db import get_db
from src.backend.models import DBResponse
from src.backend.service import EditService

router = APIRouter(prefix="/edit", tags=["edit"])


@router.post("/favit/{mtv_id}", response_model=DBResponse)
def save_mtv(
    mtv_id: int,
    db: Session = Depends(get_db),
):
    service = EditService(db)

    result = service.toggle_favorite(mtv_id)

    return DBResponse(
        meta={"results": len(result)},
        data=result,
    )
