import asyncio
import json
import tempfile
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from rnet import BlockingClient, Impersonate
from sqlalchemy.orm import Session

from src.backend.db import get_db
from src.backend.service import MediaService

# from src.backend.service import get_movie_media
from src.logic.downloader import download_hls_video_fast

router = APIRouter(prefix="/download", tags=["download"])

crawler = BlockingClient(impersonate=Impersonate.Chrome133, resolver=["9.9.9.9"])

# ---------------------------
# Download Queue
# ---------------------------


@dataclass
class DownloadJob:
    m3u8_url: str
    referer: str
    video_name: str
    progress_id: str
    type: str


download_queue: asyncio.Queue[DownloadJob] = asyncio.Queue()


async def download_worker():
    """
    Worker that continuously processes queued downloads.
    """
    while True:
        job: DownloadJob = await download_queue.get()

        try:
            await asyncio.to_thread(
                download_hls_video_fast,
                job.m3u8_url,
                job.referer,
                job.video_name,
                job.progress_id,
                job.type,
            )
        except Exception as e:
            print("Download worker error:", e)

        download_queue.task_done()


# ---------------------------
# Request Model
# ---------------------------


class DownloadRequest(BaseModel):
    mtv_id: int
    mtv_title: str
    mtv_type: str


# ---------------------------
# Start Download
# ---------------------------


@router.post("/")
async def start_download(
    request: DownloadRequest,
    db: Session = Depends(get_db),
):
    service = MediaService(db)
    progress_id = str(request.mtv_id) + "-" + str(uuid.uuid4())

    if request.mtv_type.lower() == "movie":
        server, data = service.get_movie_media(crawler, request.mtv_id)
        video_name = str(request.mtv_id) + "-" + request.mtv_title.replace(" ", "_")
    elif request.mtv_type.lower() == "tv":
        video_name = request.mtv_title
        server, data = service.get_episode_media(crawler, request.mtv_id)
    else:
        return {
            "status": "error",
            "message": "Issue with mtv_type, not provided or fetching error",
        }

    if not isinstance(data, list) or not data[0]:
        return {
            "status": "error",
            "message": "No valid stream found for vidcloud or upcloud",
        }

    # Extract info from the dictionary structure
    stream_url = data[0]
    referer = data[-1]

    job = DownloadJob(
        m3u8_url=stream_url,
        referer=referer,
        video_name=video_name,
        progress_id=progress_id,
        type=request.mtv_type.lower(),
    )

    await download_queue.put(job)

    return {
        "status": "queued",
        "progress_id": progress_id,
        "queue_position": download_queue.qsize(),
        "progress_url": f"/download/progress/{progress_id}",
    }


# ---------------------------
# Safe JSON Read
# ---------------------------


def safe_read_json(file_path: Path, retries: int = 5, delay: float = 0.05):
    """
    Safely read JSON files that might be written concurrently.
    """
    for _ in range(retries):
        try:
            with open(file_path, "r") as f:
                return json.load(f)
        except json.JSONDecodeError:
            time.sleep(delay)
        except FileNotFoundError:
            return None

    return None


# ---------------------------
# Progress Endpoint
# ---------------------------


@router.get("/progress/{progress_id}")
async def get_progress(progress_id: str):
    progress_file = Path(tempfile.gettempdir()) / f"{progress_id}.json"

    if not progress_file.exists():
        return {"progress": 0, "status": "initializing"}

    data = safe_read_json(progress_file)

    if data is None:
        return {"progress": 0, "status": "reading"}

    return data


# ---------------------------
# Queue Status
# ---------------------------


@router.get("/queue")
async def queue_status():
    return {"pending_downloads": download_queue.qsize()}
