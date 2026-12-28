from app.core.config import settings
from app.providers.base import BaseProvider, ProviderError

class EIAProvider(BaseProvider):
    provider_id = "eia"
    base_url = "https://api.eia.gov/v2"

    async def series(self, route: str, length: int = 100):
        if not settings.eia_api_key:
            raise ProviderError("EIA_API_KEY is not configured")
        allowed = ("petroleum/", "natural-gas/", "coal/", "electricity/")
        if not route.startswith(allowed) or ".." in route:
            raise ValueError("Unsupported EIA route")
        return await self.request_json(route, params={"api_key": settings.eia_api_key, "length": min(max(length, 1), 500)})
