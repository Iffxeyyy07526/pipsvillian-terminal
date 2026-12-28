from abc import ABC
import httpx
from app.core.config import settings

class ProviderError(RuntimeError):
    pass

class BaseProvider(ABC):
    provider_id: str
    base_url: str

    async def request_json(self, path: str = "", *, params=None, headers=None, method="GET", json_body=None):
        url = self.base_url.rstrip("/") + "/" + path.lstrip("/")
        try:
            async with httpx.AsyncClient(timeout=settings.http_timeout_seconds, follow_redirects=True) as client:
                response = await client.request(method, url, params=params, headers=headers, json=json_body)
                response.raise_for_status()
                return response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise ProviderError(f"{self.provider_id} upstream request failed ({type(exc).__name__})") from exc
