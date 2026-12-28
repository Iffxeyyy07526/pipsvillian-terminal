from app.providers.base import BaseProvider

class TreasuryProvider(BaseProvider):
    provider_id = "us_treasury"
    base_url = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service"
    DATASETS = {
        "debt_to_penny": "v2/accounting/od/debt_to_penny",
        "operating_cash": "v1/accounting/dts/operating_cash_balance",
    }

    async def dataset(self, name: str, page_size: int = 100):
        if name not in self.DATASETS:
            raise ValueError("Unsupported Treasury dataset")
        return await self.request_json(self.DATASETS[name], params={"page[size]": min(max(page_size, 1), 500)})
