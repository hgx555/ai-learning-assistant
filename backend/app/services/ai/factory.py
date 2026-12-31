from app.core.config import Settings
from app.services.ai.base import AIProvider
from app.services.ai.mock import MockAIProvider


class UnavailableAIProvider:
    def __init__(self, name: str) -> None:
        self.name = name

    def ready(self) -> bool:
        return False


def get_ai_provider(settings: Settings) -> AIProvider:
    if settings.ai_provider.strip().lower() == "mock":
        return MockAIProvider()
    return UnavailableAIProvider(settings.ai_provider)
