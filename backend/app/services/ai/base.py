from typing import Protocol


class AIProvider(Protocol):
    name: str

    def ready(self) -> bool:
        """Return whether the provider is configured and usable."""
