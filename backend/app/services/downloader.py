import asyncio
import logging
import re
import shutil
import threading
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import yt_dlp
from yt_dlp.utils import DownloadError

from app.config import settings
from app.models import (
    JobStatus,
    JobStatusResponse,
    MediaInfoResponse,
    Platform,
)
from app.services.cleanup import remove_directory_safe

logger = logging.getLogger(__name__)

STANDARD_QUALITIES = [360, 480, 720, 1080]


@dataclass
class DownloadJob:
    job_id: str
    platform: Platform
    url: str
    quality: str
    job_dir: Path
    status: JobStatus = JobStatus.QUEUED
    progress: float = 0.0
    speed: Optional[str] = None
    eta: Optional[str] = None
    file_path: Optional[Path] = None
    filename: Optional[str] = None
    filesize: Optional[int] = None
    error: Optional[str] = None
    created_at: float = field(default_factory=time.time)
    completed_at: Optional[float] = None


def format_duration(seconds: Optional[int]) -> str:
    if seconds is None or seconds < 0:
        return "0:00"
    seconds = int(seconds)
    hours, rem = divmod(seconds, 3600)
    minutes, secs = divmod(rem, 60)
    if hours > 0:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def sanitize_filename(raw_title: str, ext: str = "mp4") -> str:
    cleaned = re.sub(r'[\\/*?:"<>|\r\n\t]+', "_", raw_title or "mediasnap_video").strip(" ._")
    if not cleaned:
        cleaned = "mediasnap_video"
    cleaned = cleaned[:100]
    ext = ext.lstrip(".").lower() or "mp4"
    if not cleaned.lower().endswith(f".{ext}"):
        return f"{cleaned}.{ext}"
    return cleaned


def extract_available_qualities(info: dict) -> List[str]:
    formats = info.get("formats") or []
    heights = [
        int(fmt["height"])
        for fmt in formats
        if isinstance(fmt, dict) and fmt.get("height") and fmt.get("vcodec") != "none"
    ]
    if not heights:
        return ["360p", "480p", "720p", "1080p"]

    max_height = max(heights)
    available = [f"{q}p" for q in STANDARD_QUALITIES if q <= max_height]
    if not available:
        available = ["360p"]
    return available


def map_ytdlp_error(exc: Exception, platform: Platform) -> str:
    msg = str(exc).lower()
    if "private" in msg or "sign in" in msg or "login" in msg or "cookies" in msg or "authentication" in msg:
        return (
            f"This {platform.value.capitalize()} video requires authentication or is private. "
            "MediaSnap only supports publicly accessible content."
        )
    if "drm" in msg or "protected" in msg:
        return "This content is DRM-protected and cannot be downloaded."
    if "unavailable" in msg or "not available" in msg or "removed" in msg or "404" in msg:
        return "This video is unavailable or has been removed."
    if "429" in msg or "rate limit" in msg or "too many requests" in msg:
        return "The platform is temporarily rate-limiting requests. Please try again in a moment."
    if "age" in msg and "confirm" in msg:
        return "Age-restricted videos that require sign-in are not supported."
    if "unsupported url" in msg:
        return f"Unsupported {platform.value.capitalize()} URL."
    if "timed out" in msg or "timeout" in msg or "connection" in msg:
        return "Network error while contacting the platform. Please try again."
    return f"Unable to process this {platform.value.capitalize()} video. Please verify the URL is public and try again."


class DownloaderService:
    def __init__(self) -> None:
        self.jobs: Dict[str, DownloadJob] = {}
        self.lock = threading.Lock()
        settings.temp_dir_path.mkdir(parents=True, exist_ok=True)

    def _base_ydl_opts(self) -> dict:
        return {
            "quiet": True,
            "no_warnings": True,
            "noplaylist": True,
            "nocheckcertificate": False,
            "socket_timeout": 20,
            "retries": 2,
        }

    async def extract_info(self, url: str, platform: Platform) -> MediaInfoResponse:
        def _extract() -> dict:
            opts = {
                **self._base_ydl_opts(),
                "skip_download": True,
            }
            with yt_dlp.YoutubeDL(opts) as ydl:
                return ydl.extract_info(url, download=False)

        try:
            info = await asyncio.to_thread(_extract)
        except DownloadError as exc:
            raise ValueError(map_ytdlp_error(exc, platform)) from exc
        except Exception as exc:
            logger.exception("Unexpected metadata extraction error for %s", platform.value)
            raise ValueError(map_ytdlp_error(exc, platform)) from exc

        if not info:
            raise ValueError("Could not retrieve video metadata.")

        duration_val = info.get("duration")
        duration_int = int(duration_val) if isinstance(duration_val, (int, float)) else None

        return MediaInfoResponse(
            platform=platform,
            title=info.get("title") or "Untitled Video",
            thumbnail=info.get("thumbnail"),
            duration=duration_int,
            duration_string=format_duration(duration_int),
            uploader=info.get("uploader") or info.get("channel") or info.get("uploader_id"),
            available_qualities=extract_available_qualities(info),
            webpage_url=info.get("webpage_url") or url,
        )

    def start_download(self, url: str, platform: Platform, quality: str) -> DownloadJob:
        job_id = str(uuid.uuid4())
        job_dir = settings.temp_dir_path / job_id
        job_dir.mkdir(parents=True, exist_ok=True)

        job = DownloadJob(
            job_id=job_id,
            platform=platform,
            url=url,
            quality=quality,
            job_dir=job_dir,
            status=JobStatus.QUEUED,
        )
        with self.lock:
            self.jobs[job_id] = job

        asyncio.create_task(self._run_download_task(job))
        return job

    async def _run_download_task(self, job: DownloadJob) -> None:
        try:
            await asyncio.to_thread(self._execute_download, job)
        except Exception as exc:
            logger.exception("Download task failed for job %s", job.job_id)
            with self.lock:
                job.status = JobStatus.ERROR
                job.error = map_ytdlp_error(exc, job.platform)
                job.completed_at = time.time()

    def _execute_download(self, job: DownloadJob) -> None:
        height = int(job.quality.rstrip("p")) if job.quality.endswith("p") else 720
        has_ffmpeg = shutil.which("ffmpeg") is not None

        if has_ffmpeg:
            format_spec = (
                f"bestvideo[height<=?{height}][ext=mp4]+bestaudio[ext=m4a]/"
                f"bestvideo[height<=?{height}]+bestaudio/"
                f"best[height<=?{height}][ext=mp4]/"
                f"best[height<=?{height}]/best"
            )
        else:
            format_spec = f"best[height<=?{height}][ext=mp4]/best[height<=?{height}]/best"

        def progress_hook(d: dict) -> None:
            status = d.get("status")
            if status == "downloading":
                total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                downloaded = d.get("downloaded_bytes") or 0
                pct = min(95.0, (downloaded / total) * 95.0) if total > 0 else 10.0
                speed_val = d.get("_speed_str")
                eta_val = d.get("_eta_str")
                with self.lock:
                    job.status = JobStatus.DOWNLOADING
                    job.progress = round(pct, 1)
                    job.speed = speed_val.strip() if isinstance(speed_val, str) else None
                    job.eta = eta_val.strip() if isinstance(eta_val, str) else None
            elif status == "finished":
                with self.lock:
                    job.status = JobStatus.PROCESSING
                    job.progress = 96.0
                    job.speed = None
                    job.eta = None

        opts = {
            **self._base_ydl_opts(),
            "format": format_spec,
            "outtmpl": str(job.job_dir / "%(id)s.%(ext)s"),
            "progress_hooks": [progress_hook],
            "max_filesize": settings.max_filesize_mb * 1024 * 1024,
        }
        if has_ffmpeg:
            opts["merge_output_format"] = "mp4"

        with self.lock:
            job.status = JobStatus.DOWNLOADING
            job.progress = 1.0

        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(job.url, download=True)
        except DownloadError as exc:
            with self.lock:
                job.status = JobStatus.ERROR
                job.error = map_ytdlp_error(exc, job.platform)
                job.completed_at = time.time()
            remove_directory_safe(job.job_dir)
            return

        # Locate the isolated output file inside job.job_dir
        files = [f for f in job.job_dir.iterdir() if f.is_file() and not f.name.endswith(".part")]
        if not files:
            with self.lock:
                job.status = JobStatus.ERROR
                job.error = "Download finished, but no output file was produced."
                job.completed_at = time.time()
            remove_directory_safe(job.job_dir)
            return

        # Prefer merged mp4 if multiple files exist
        output_file = max(files, key=lambda p: p.stat().st_size)
        ext = output_file.suffix.lstrip(".") or "mp4"
        safe_name = sanitize_filename(info.get("title") if info else "mediasnap_video", ext=ext)

        with self.lock:
            job.file_path = output_file
            job.filename = safe_name
            job.filesize = output_file.stat().st_size
            job.status = JobStatus.READY
            job.progress = 100.0
            job.completed_at = time.time()

    def get_job_status(self, job_id: str, platform: Platform) -> Optional[JobStatusResponse]:
        with self.lock:
            job = self.jobs.get(job_id)
            if not job or job.platform != platform:
                return None
            return JobStatusResponse(
                job_id=job.job_id,
                platform=job.platform,
                status=job.status,
                progress=job.progress,
                speed=job.speed,
                eta=job.eta,
                filename=job.filename,
                filesize=job.filesize,
                error=job.error,
            )

    def get_job_file(self, job_id: str, platform: Platform) -> Optional[Tuple[Path, str]]:
        with self.lock:
            job = self.jobs.get(job_id)
            if not job or job.platform != platform or job.status != JobStatus.READY:
                return None
            if not job.file_path or not job.file_path.exists():
                return None
            return job.file_path, job.filename or "mediasnap_video.mp4"

    def cleanup_job(self, job_id: str) -> None:
        with self.lock:
            job = self.jobs.pop(job_id, None)
        if job:
            remove_directory_safe(job.job_dir)


downloader_service = DownloaderService()
