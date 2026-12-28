from app.providers.base import BaseProvider
from app.core.config import settings

class BLSProvider(BaseProvider):
    provider_id = "bls"
    base_url = "https://api.bls.gov/publicAPI/v2"

    async def series(self, series_id: str, start_year: int, end_year: int):
        if end_year < start_year or end_year - start_year > 20:
            raise ValueError("Invalid BLS year range")
        body = {"seriesid": [series_id], "startyear": str(start_year), "endyear": str(end_year)}
        if settings.bls_api_key:
            body["registrationkey"] = settings.bls_api_key
        return await self.request_json("timeseries/data/", method="POST", json_body=body)
