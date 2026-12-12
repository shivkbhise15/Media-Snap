from pathlib import Path
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app.main import app
from app.models import MediaInfoResponse, Platform
from app.services.downloader import downloader_service

client = TestClient(app)


def test_health_check():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "MediaSnap"}


def test_youtube_url_validation_rejects_invalid_and_instagram():
    for bad_url in [
        "not-a-url",
        "ftp://youtube.com/watch?v=dQw4w9WgXcQ",
        "https://www.instagram.com/reel/ABC123/",
        "https://www.youtube.com/channel/UC12345",
    ]:
        res = client.post("/api/youtube/info", json={"url": bad_url})
        assert res.status_code == 400


def test_instagram_url_validation_rejects_invalid_and_youtube():
    for bad_url in [
        "not-a-url",
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "https://www.instagram.com/someuser/",
    ]:
        res = client.post("/api/instagram/info", json={"url": bad_url})
        assert res.status_code == 400


def test_youtube_info_success_mocked():
    mock_info = MediaInfoResponse(
        platform=Platform.YOUTUBE,
        title="Sample Public Video",
        thumbnail="https://i.ytimg.com/vi/dQw4w9WgXcQ/hqdefault.jpg",
        duration=212,
        duration_string="3:32",
        uploader="Sample Channel",
        available_qualities=["360p", "480p", "720p", "1080p"],
        webpage_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    )
    with patch.object(downloader_service, "extract_info", new=AsyncMock(return_value=mock_info)):
        res = client.post(
            "/api/youtube/info",
            json={"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"},
        )
    assert res.status_code == 200
    data = res.json()
    assert data["platform"] == "youtube"
    assert data["title"] == "Sample Public Video"
    assert data["duration_string"] == "3:32"
    assert "720p" in data["available_qualities"]


def test_instagram_info_success_mocked():
    mock_info = MediaInfoResponse(
        platform=Platform.INSTAGRAM,
        title="Sample Reel",
        thumbnail="https://example.com/thumb.jpg",
        duration=30,
        duration_string="0:30",
        uploader="creator",
        available_qualities=["720p", "1080p"],
        webpage_url="https://www.instagram.com/reel/Cxample123/",
    )
    with patch.object(downloader_service, "extract_info", new=AsyncMock(return_value=mock_info)):
        res = client.post(
            "/api/instagram/info",
            json={"url": "https://www.instagram.com/reel/Cxample123/"},
        )
    assert res.status_code == 200
    data = res.json()
    assert data["platform"] == "instagram"
    assert data["title"] == "Sample Reel"


def test_unknown_job_returns_404():
    res_yt = client.get("/api/youtube/status/nonexistent-id")
    res_ig = client.get("/api/instagram/status/nonexistent-id")
    assert res_yt.status_code == 404
    assert res_ig.status_code == 404


def test_file_serving_and_cleanup(tmp_path: Path):
    job_id = "test-job-123"
    job_dir = tmp_path / job_id
    job_dir.mkdir(parents=True)
    video_file = job_dir / "video.mp4"
    video_file.write_bytes(b"fake-mp4-bytes")

    from app.models import JobStatus
    from app.services.downloader import DownloadJob

    job = DownloadJob(
        job_id=job_id,
        platform=Platform.YOUTUBE,
        url="https://youtu.be/dQw4w9WgXcQ",
        quality="720p",
        job_dir=job_dir,
        status=JobStatus.READY,
        progress=100.0,
        file_path=video_file,
        filename="Sample Video.mp4",
        filesize=video_file.stat().st_size,
    )
    downloader_service.jobs[job_id] = job

    status_res = client.get(f"/api/youtube/status/{job_id}")
    assert status_res.status_code == 200
    status_data = status_res.json()
    assert "file_path" not in status_data
    assert status_data["filename"] == "Sample Video.mp4"

    file_res = client.get(f"/api/youtube/file/{job_id}")
    assert file_res.status_code == 200
    assert file_res.content == b"fake-mp4-bytes"
    assert "attachment" in file_res.headers["content-disposition"]
    # Background task should clean up the temp directory and job entry
    assert job_id not in downloader_service.jobs
    assert not job_dir.exists()
