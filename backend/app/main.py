import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import instagram, youtube
from app.services.cleanup import cleanup_loop
from app.services.downloader import downloader_service


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings.temp_dir_path.mkdir(parents=True, exist_ok=True)
    cleanup_task = asyncio.create_task(
        cleanup_loop(downloader_service.jobs, downloader_service.lock)
    )
    try:
        yield
    finally:
        cleanup_task.cancel()
        try:
            await cleanup_task
        except asyncio.CancelledError:
            pass


app = FastAPI(
    title="MediaSnap API",
    description="Backend API for downloading public YouTube videos and Instagram Reels.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
    expose_headers=["Content-Disposition", "Content-Length"],
)

app.include_router(youtube.router)
app.include_router(instagram.router)


@app.get("/api/health")
async def health_check() -> dict:
    return {"status": "ok", "service": "MediaSnap"}
