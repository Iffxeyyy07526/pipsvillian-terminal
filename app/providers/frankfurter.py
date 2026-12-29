from app.providers.base import BaseProvider, ProviderError

SYMBOLS = {
    "XAUUSD": ("xau", "usd", "Gold (troy ounce) / US Dollar"),
    "EURUSD": ("eur", "usd", "Euro / US Dollar"),
    "GBPUSD": ("gbp", "usd", "Pound Sterling / US Dollar"),
    "USDJPY": ("usd", "jpy", "US Dollar / Japanese Yen"),
    "USDINR": ("usd", "inr", "US Dollar / Indian Rupee"),
}

class FrankfurterProvider(BaseProvider):
    provider_id = "frankfurter_reference"
    base_url = "https://api.frankfurter.dev"

    async def latest(self, symbol: str):
        mapped = SYMBOLS.get(symbol.upper())
        if not mapped:
            raise ValueError("Unsupported reference instrument")
        base, quote, label = mapped
        payload = await self.request_json(
            f"v2/rate/{base}/{quote}",
            headers={"Accept": "application/json"},
        )
        try:
            rate = float(payload["rate"])
            reference_date = str(payload["date"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ProviderError("Reference-rate response was incomplete") from exc
        if rate <= 0:
            raise ProviderError("Reference-rate response contained a non-positive rate")
        return {
            "symbol": symbol.upper(),
            "label": label,
            "base": base.upper(),
            "quote": quote.upper(),
            "price": rate,
            "reference_date": reference_date,
            "rate_type": "daily_reference_mid",
            "is_tradable_quote": False,
            "bid": None,
            "ask": None,
        }

    async def history(self, symbol: str, start_date: str, end_date: str):
        mapped = SYMBOLS.get(symbol.upper())
        if not mapped:
            raise ValueError("Unsupported reference instrument")
        base, quote, _ = mapped
        payload = await self.request_json(
            "v2/rates",
            params={"base": base, "quotes": quote, "from": start_date, "to": end_date},
            headers={"Accept": "application/json"},
        )
        if not isinstance(payload, list):
            raise ProviderError("Reference history response was not a list")
        rows = []
        for item in payload:
            try:
                rate = float(item["rate"])
                date = str(item["date"])
            except (KeyError, TypeError, ValueError):
                continue
            if rate > 0:
                rows.append({"date": date, "close": rate})
        rows.sort(key=lambda row: row["date"])
        return {
            "symbol": symbol.upper(),
            "base": base.upper(),
            "quote": quote.upper(),
            "interval": "daily_reference",
            "candles": rows,
            "rate_type": "daily_reference_mid",
            "is_tradable_quote": False,
        }
