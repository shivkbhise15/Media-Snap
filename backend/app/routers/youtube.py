from app.models import Platform
from app.routers.common import create_platform_router
from app.services.validators import validate_youtube_url

router = create_platform_router(
    platform=Platform.YOUTUBE,
    validator=validate_youtube_url,
    prefix="/api/youtube",
    tag="YouTube",
)
