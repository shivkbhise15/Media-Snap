from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class Platform(str, Enum):
    YOUTUBE = "youtube"
    INSTAGRAM = "instagram"


class QualityOption(str, Enum):
    P360 = "360p"
    P480 = "480p"
    P720 = "720p"
    P1080 = "1080p"


class JobStatus(str, Enum):
    QUEUED = "queued"
    DOWNLOADING = "downloading"
    PROCESSING = "processing"
    READY = "ready"
    ERROR = "error"


class MediaInfoRequest(BaseModel):
    url: str = Field(..., min_length=8, max_length=2048, description="Public video URL")


class DownloadRequest(BaseModel):
    url: str = Field(..., min_length=8, max_length=2048, description="Public video URL")
    quality: QualityOption = Field(default=QualityOption.P720, description="Preferred maximum resolution")


class MediaInfoResponse(BaseModel):
    platform: Platform
    title: str
    thumbnail: Optional[str] = None
    duration: Optional[int] = None
    duration_string: str = "0:00"
    uploader: Optional[str] = None
    available_qualities: List[str] = Field(default_factory=list)
    webpage_url: str


class DownloadJobResponse(BaseModel):
    job_id: str
    platform: Platform
    status: JobStatus


class JobStatusResponse(BaseModel):
    job_id: str
    platform: Platform
    status: JobStatus
    progress: float = 0.0
    speed: Optional[str] = None
    eta: Optional[str] = None
    filename: Optional[str] = None
    filesize: Optional[int] = None
    error: Optional[str] = None
