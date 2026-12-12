from app.models import Platform
from app.routers.common import create_platform_router
from app.services.validators import validate_instagram_url

router = create_platform_router(
    platform=Platform.INSTAGRAM,
    validator=validate_instagram_url,
    prefix="/api/instagram",
    tag="Instagram",
)
