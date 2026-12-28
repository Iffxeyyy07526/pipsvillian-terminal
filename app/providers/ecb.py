from app.providers.base import BaseProvider

class ECBProvider(BaseProvider):
    provider_id = "ecb"
    base_url = "https://data-api.ecb.europa.eu/service"

    async def series(self, flow: str, key: str, start_period: str | None = None):
        params = {"format": "jsondata"}
        if start_period:
            params["startPeriod"] = start_period
        return await self.request_json(f"data/{flow}/{key}", params=params,
            headers={"Accept": "application/vnd.sdmx.data+json;version=2"})
