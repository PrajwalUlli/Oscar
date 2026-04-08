import io
import os
from typing import List
from urllib.parse import urlparse

import requests
from fastapi import APIRouter, Depends, HTTPException
from rnet import BlockingClient, Impersonate
from sqlalchemy.orm import Session

from src.backend.db import get_db
from src.backend.models import DBResponse
from src.backend.service import EditService

# from fastapi.responses import JSONResponse

router = APIRouter(prefix="/share", tags=["share"])

crawler = BlockingClient(impersonate=Impersonate.Chrome133, resolver=["9.9.9.9"])


@router.post("/upload")
def save_mtv(data: List[str]):
    """
    Takes a list of strings, prepends the USER env var,
    and saves as a single-line space-separated .txt file.
    """
    if not data:
        raise HTTPException(status_code=400, detail="Data list is empty")

    # 1. Get the USER environment variable
    user_prefix = os.getenv("USER", "UNKNOWN")

    # 2. Join all elements into one string
    raw_joined = " ".join(data)

    # 3. Normalize whitespace (The "Fix")
    # .split() without arguments splits by any whitespace and discards empty strings.
    # " ".join(...) then puts exactly one space between them.
    clean_data = " ".join(raw_joined.split())

    # 4. Final string: USER DATA1 DATA2 ...
    full_content = f"{user_prefix} {clean_data}"

    # Convert to bytes for upload
    file_obj = io.BytesIO(full_content.encode("utf-8"))

    headers = {
        "User-Agent": "curl/8.0.1",
        "Accept": "*/*",
    }

    try:
        response = requests.post(
            "https://0x0.st/",
            files={"file": ("share.txt", file_obj, "text/plain")},
            headers=headers,
        )
        response.raise_for_status()
    except requests.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Storage provider error: {str(e)}")

    # Extract ID from the returned URL
    full_url = response.text.strip()
    file_id = os.path.splitext(os.path.basename(urlparse(full_url).path))[0]

    return {"status": "uploaded", "key": file_id}


@router.get("/fetch/{file_id}")
def download_mtv(
    file_id: str,
    db: Session = Depends(get_db),
):
    service = EditService(db)

    url = f"https://0x0.st/{file_id}.txt"

    response = requests.get(url)

    if response.status_code == 404:
        raise HTTPException(status_code=404, detail="File not found")

    if not response.ok:
        raise HTTPException(
            status_code=response.status_code, detail="Failed to fetch file"
        )

    # return JSONResponse(content={"data": response.text.strip()})
    data = response.text.strip()
    result = service.add_recommendeds(crawler, data)
    return DBResponse(
        meta={"results": len(result)},
        data=result,
    )
