from app.core.config import settings
from app.providers.base import BaseProvider, ProviderError

class SECProvider(BaseProvider):
    provider_id = "sec"
    base_url = "https://data.sec.gov"

    async def company_facts(self, cik: str):
        if not cik.isdigit() or len(cik) > 10:
            raise ValueError("CIK must contain up to 10 digits")
        if "contact@example.com" in settings.sec_user_agent:
            raise ProviderError("Set SEC_USER_AGENT to an application name and valid contact")
        return await self.request_json(
            f"api/xbrl/companyfacts/CIK{cik.zfill(10)}.json",
            headers={"User-Agent": settings.sec_user_agent, "Accept-Encoding": "gzip, deflate"},
        )
