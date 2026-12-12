import re
from urllib.parse import parse_qs, urlparse


YOUTUBE_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
}

INSTAGRAM_HOSTS = {
    "instagram.com",
    "www.instagram.com",
    "m.instagram.com",
}

YOUTUBE_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{6,20}$")
INSTAGRAM_REEL_PATTERN = re.compile(r"^/(?:reel|reels|p)/([A-Za-z0-9_-]+)/?$")


def _normalize_url(raw_url: str) -> str:
    url = raw_url.strip()
    if not url:
        raise ValueError("Please enter a valid video URL.")
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("URL must start with http:// or https://.")
    if not parsed.netloc:
        raise ValueError("URL is missing a valid domain.")
    return url


def validate_youtube_url(raw_url: str) -> str:
    url = _normalize_url(raw_url)
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()

    if host not in YOUTUBE_HOSTS:
        raise ValueError("Please provide a valid YouTube video URL (youtube.com or youtu.be).")

    if host == "youtu.be":
        video_id = parsed.path.lstrip("/").split("/")[0]
        if not YOUTUBE_ID_PATTERN.match(video_id):
            raise ValueError("Invalid YouTube short link. Please check the video ID.")
        return url

    path = parsed.path.rstrip("/")
    if path == "/watch":
        query = parse_qs(parsed.query)
        video_ids = query.get("v", [])
        if not video_ids or not YOUTUBE_ID_PATTERN.match(video_ids[0]):
            raise ValueError("Invalid YouTube watch URL. Missing or malformed video ID.")
        return url

    for prefix in ("/shorts/", "/embed/", "/live/"):
        if path.startswith(prefix):
            video_id = path[len(prefix):].split("/")[0]
            if YOUTUBE_ID_PATTERN.match(video_id):
                return url

    raise ValueError("Unsupported YouTube URL format. Please use a direct video, Shorts, or youtu.be link.")


def validate_instagram_url(raw_url: str) -> str:
    url = _normalize_url(raw_url)
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()

    if host not in INSTAGRAM_HOSTS:
        raise ValueError("Please provide a valid Instagram Reel URL (instagram.com).")

    if not INSTAGRAM_REEL_PATTERN.match(parsed.path):
        raise ValueError("Unsupported Instagram URL. Please provide a public Instagram Reel link (/reel/...).")

    return url
