from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings
from app.schemas.health import HealthResponse
from app.services.ai.factory import get_ai_provider

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health(settings: Settings = Depends(get_settings)) -> HealthResponse:
    provider = get_ai_provider(settings)
    return HealthResponse(
        status="ok",
        service=settings.app_name,
        version=settings.app_version,
        ai_provider=provider.name,
        ai_ready=provider.ready(),
    )
