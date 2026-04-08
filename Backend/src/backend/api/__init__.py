# MAIN ROUTE ENTRY
from fastapi import APIRouter

from .download_api import router as download_router
from .edit_api import router as edit_router
from .media_api import router as media_router
from .save_api import router as save_router
from .search_api import router as search_router
from .share_api import router as share_router

# MAIN
router = APIRouter(prefix="/mtv")

# /mtv/search
router.include_router(search_router)

# /mtv/save
router.include_router(save_router)

# /mtv/media
router.include_router(media_router)

# /mtv/share
router.include_router(share_router)

# /mtv/edit
router.include_router(edit_router)

# /mtv/download
router.include_router(download_router)
