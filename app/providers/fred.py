from app.core.config import settings
from app.providers.base import BaseProvider, ProviderError

class FREDProvider(BaseProvider):
    provider_id = "fred"
    base_url = "https://api.stlouisfed.org/fred"

    async def observations(self, series_id: str, limit: int = 100):
        if not settings.fred_api_key:
            raise ProviderError("FRED_API_KEY is not configured")
        payload = await self.request_json(
            "series/observations",
            params={"series_id": series_id, "api_key": settings.fred_api_key, "file_type": "json",
                    "limit": min(max(limit, 1), 1000), "sort_order": "desc"},
        )
        return {"series_id": series_id, "observations": payload.get("observations", [])}

    async def release_dates(self, realtime_start: str | None = None, realtime_end: str | None = None, limit: int = 100):
        if not settings.fred_api_key:
            raise ProviderError("FRED_API_KEY is not configured")
        params = {"api_key": settings.fred_api_key, "file_type": "json", "limit": min(max(limit, 1), 1000), "order_by": "release_date", "sort_order": "asc"}
        if realtime_start:
            params["realtime_start"] = realtime_start
        if realtime_end:
            params["realtime_end"] = realtime_end
        payload = await self.request_json("releases/dates", params=params)
        return {"release_dates": payload.get("release_dates", []), "count": payload.get("count")}
