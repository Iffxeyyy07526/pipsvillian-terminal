from datetime import datetime, timezone
from app.core.config import settings
from app.providers.base import BaseProvider, ProviderError

SYMBOLS = {"XAUUSD":"XAU/USD","EURUSD":"EUR/USD","GBPUSD":"GBP/USD","USDJPY":"USD/JPY","BTCUSD":"BTC/USD"}

class TwelveDataProvider(BaseProvider):
    provider_id = "twelve_data"
    base_url = "https://api.twelvedata.com"

    @staticmethod
    def configured() -> bool:
        return bool(settings.twelve_data_api_key and settings.twelve_data_public_display_license)

    async def quote(self, symbol: str):
        if not settings.twelve_data_api_key:
            raise ProviderError("TWELVE_DATA_API_KEY is not configured")
        if not settings.twelve_data_public_display_license:
            raise ProviderError("Public market-data display is disabled until the applicable redistribution licence is confirmed")
        mapped = SYMBOLS.get(symbol.upper())
        if not mapped:
            raise ValueError("Unsupported instrument")
        payload = await self.request_json("quote", params={"symbol":mapped,"apikey":settings.twelve_data_api_key})
        if payload.get("status") == "error" or payload.get("code"):
            raise ProviderError("Twelve Data rejected the quote request")
        try:
            price = float(payload.get("close") or payload.get("price"))
        except (TypeError,ValueError) as exc:
            raise ProviderError("Twelve Data quote did not contain a valid price") from exc
        try:
            timestamp = int(payload["timestamp"]) if payload.get("timestamp") is not None else None
        except (TypeError,ValueError):
            timestamp = None
        age = max(0,datetime.now(timezone.utc).timestamp()-timestamp) if timestamp else None
        status = "live" if age is not None and age <= max(30,settings.twelve_data_stale_seconds) else "stale"
        def number(key):
            try: return float(payload[key]) if payload.get(key) not in (None,"") else None
            except (TypeError,ValueError): return None
        return {"symbol":symbol.upper(),"provider_symbol":mapped,"price":price if status == "live" else None,"bid":number("bid") if status == "live" else None,"ask":number("ask") if status == "live" else None,"timestamp":timestamp,"age_seconds":round(age,2) if age is not None else None,"provider_status":status,"meta":{"exchange":payload.get("exchange"),"currency_base":payload.get("currency_base"),"currency_quote":payload.get("currency_quote")}}

    async def candles(self,symbol:str,interval:str,outputsize:int=200):
        if not self.configured():
            raise ProviderError("Twelve Data key and public-display licence confirmation are required")
        mapped=SYMBOLS.get(symbol.upper())
        if not mapped: raise ValueError("Unsupported instrument")
        if interval not in {"1min","5min","15min","30min","1h","4h","1day","1week","1month"}:
            raise ValueError("Unsupported candle interval")
        payload=await self.request_json("time_series",params={"symbol":mapped,"interval":interval,"outputsize":min(max(outputsize,1),5000),"apikey":settings.twelve_data_api_key,"order":"ASC"})
        if payload.get("status")=="error" or payload.get("code"):
            raise ProviderError("Twelve Data rejected the historical candle request")
        if not isinstance(payload.get("values"),list):
            raise ProviderError("Twelve Data candle response is missing values")
        return {"symbol":symbol.upper(),"provider_symbol":mapped,"interval":interval,"meta":payload.get("meta",{}),"candles":payload["values"]}
