from typing import Callable
from urllib.parse import quote

from fastapi import APIRouter, BackgroundTasks, HTTPException
from fastapi.responses import StreamingResponse

from app.models import (
    DownloadJobResponse,
    DownloadRequest,
    JobStatusResponse,
    MediaInfoRequest,
    MediaInfoResponse,
    Platform,
)
from app.services.downloader import downloader_service

CHUNK_SIZE = 1024 * 256  # 256 KB


def _iter_file(file_path):
    with open(file_path, "rb") as f:
        while chunk := f.read(CHUNK_SIZE):
            yield chunk


def create_platform_router(
    platform: Platform,
    validator: Callable[[str], str],
    prefix: str,
    tag: str,
) -> APIRouter:
    router = APIRouter(prefix=prefix, tags=[tag])

    @router.post("/info", response_model=MediaInfoResponse)
    async def get_media_info(payload: MediaInfoRequest) -> MediaInfoResponse:
        try:
            validated_url = validator(payload.url)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        try:
            return await downloader_service.extract_info(validated_url, platform)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @router.post("/download", response_model=DownloadJobResponse)
    async def start_download(payload: DownloadRequest) -> DownloadJobResponse:
        try:
            validated_url = validator(payload.url)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        job = downloader_service.start_download(
            url=validated_url,
            platform=platform,
            quality=payload.quality.value,
        )
        return DownloadJobResponse(
            job_id=job.job_id,
            platform=job.platform,
            status=job.status,
        )

    @router.get("/status/{job_id}", response_model=JobStatusResponse)
    async def get_download_status(job_id: str) -> JobStatusResponse:
        status = downloader_service.get_job_status(job_id, platform)
        if not status:
            raise HTTPException(status_code=404, detail="Download job not found or expired.")
        return status

    @router.get("/file/{job_id}")
    async def download_file(job_id: str, background_tasks: BackgroundTasks) -> StreamingResponse:
        result = downloader_service.get_job_file(job_id, platform)
        if not result:
            raise HTTPException(status_code=404, detail="Download file is not ready or has expired.")

        file_path, filename = result
        ascii_fallback = filename.encode("ascii", "ignore").decode("ascii") or "mediasnap_video.mp4"
        encoded_filename = quote(filename)

        background_tasks.add_task(downloader_service.cleanup_job, job_id)

        headers = {
            "Content-Disposition": (
                f'attachment; filename="{ascii_fallback}"; '
                f"filename*=UTF-8''{encoded_filename}"
            ),
            "Content-Length": str(file_path.stat().st_size),
        }

        return StreamingResponse(
            _iter_file(file_path),
            media_type="video/mp4",
            headers=headers,
        )

    return router
