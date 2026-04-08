# import asyncio

# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from uvicorn import run

# from src.backend.api import router as mtv_router
# from src.backend.api.download_api import download_worker
# from src.backend.db.base import Base
# from src.backend.db.session import engine

# Base.metadata.create_all(bind=engine)

# app = FastAPI()

# # Routers
# app.include_router(mtv_router)

# # CORS
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=[
#         "http://localhost:5173",
#         "http://192.168.0.102:5173",
#         "http://10.157.74.54:5173",
#         "http://10.11.223.216:5173",
#         "*",
#     ],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )


# # ---------------------------
# # Start Download Workers
# # ---------------------------


# @app.on_event("startup")
# async def start_download_workers():
#     worker_count = 2  # number of simultaneous downloads

#     for _ in range(worker_count):
#         asyncio.create_task(download_worker())


# # ---------------------------
# # Run Server
# # ---------------------------

# if __name__ == "__main__":
#     run("main:app", host="0.0.0.0", port=5678, reload=True)

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from uvicorn import run

from src.backend.api import router as mtv_router
from src.backend.api.download_api import download_worker
from src.backend.db.base import Base
from src.backend.db.session import engine

Base.metadata.create_all(bind=engine)


# ---------------------------
# Lifespan (Startup / Shutdown)
# ---------------------------


@asynccontextmanager
async def lifespan(app: FastAPI):
    worker_count = 2  # number of parallel downloads

    workers = []

    for _ in range(worker_count):
        task = asyncio.create_task(download_worker())
        workers.append(task)

    print(f"Started {worker_count} download workers")

    yield

    # Optional cleanup on shutdown
    for task in workers:
        task.cancel()


# ---------------------------
# FastAPI App
# ---------------------------

app = FastAPI(lifespan=lifespan)

# Routers
app.include_router(mtv_router)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://192.168.0.102:5173",
        "http://10.157.74.54:5173",
        "http://10.11.223.216:5173",
        "*",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------
# Run Server
# ---------------------------

if __name__ == "__main__":
    run("main:app", host="0.0.0.0", port=5678, reload=True)
