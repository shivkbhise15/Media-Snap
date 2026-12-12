import asyncio
import logging
import shutil
import time
from pathlib import Path
from typing import Dict

from app.config import settings

logger = logging.getLogger(__name__)


def remove_directory_safe(path: Path) -> None:
    """Safely remove a temporary job directory if it exists."""
    try:
        if path.exists() and path.is_dir():
            shutil.rmtree(path, ignore_errors=True)
    except Exception as exc:
        logger.warning("Failed to remove temp directory %s: %s", path.name, exc)


async def cleanup_loop(jobs: Dict[str, object], lock) -> None:
    """Periodically remove expired job records and temporary files."""
    temp_root = settings.temp_dir_path
    temp_root.mkdir(parents=True, exist_ok=True)

    while True:
        try:
            now = time.time()
            ttl = settings.file_ttl_seconds
            expired_ids = []

            with lock:
                for job_id, job in list(jobs.items()):
                    ref_time = job.completed_at if job.completed_at is not None else job.created_at
                    if now - ref_time > ttl:
                        expired_ids.append((job_id, job.job_dir))
                for job_id, _ in expired_ids:
                    jobs.pop(job_id, None)

            for _, job_dir in expired_ids:
                remove_directory_safe(job_dir)

            # Also clean up any orphaned directories older than TTL
            if temp_root.exists():
                for child in temp_root.iterdir():
                    if child.is_dir():
                        try:
                            age = now - child.stat().st_mtime
                            if age > ttl:
                                remove_directory_safe(child)
                        except OSError:
                            pass
        except Exception as exc:
            logger.warning("Cleanup loop error: %s", exc)

        await asyncio.sleep(settings.cleanup_interval_seconds)
