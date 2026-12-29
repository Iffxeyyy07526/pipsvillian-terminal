from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field, model_validator
from app.core.config import settings
from app.providers.base import ProviderError
from app.providers.fred import FREDProvider
from app.providers.ecb import ECBProvider
from app.providers.treasury import TreasuryProvider
from app.providers.eia import EIAProvider
from app.providers.bls import BLSProvider
from app.providers.sec import SECProvider
from app.providers.twelve_data import TwelveDataProvider, SYMBOLS as TWELVE_SYMBOLS
from app.providers.frankfurter import FrankfurterProvider, SYMBOLS as REFERENCE_SYMBOLS
from datetime import date, timedelta

router = APIRouter()

PROVIDERS = [
    {"id":"fred","name":"Federal Reserve Economic Data","category":"Macro","auth":"API key","state":"ready","detail":"US macroeconomic time series."},
    {"id":"ecb","name":"European Central Bank Data Portal","category":"FX reference","auth":"Public access","state":"ready","detail":"Reference rates and statistics, not executable quotes."},
    {"id":"us_treasury","name":"US Treasury Fiscal Data","category":"Macro","auth":"Public access","state":"ready","detail":"Debt, cash and fiscal datasets."},
    {"id":"eia","name":"US Energy Information Administration","category":"Commodities","auth":"API key","state":"ready","detail":"Energy supply and inventory statistics."},
    {"id":"bls","name":"US Bureau of Labor Statistics","category":"Macro","auth":"Optional key","state":"ready","detail":"Labour, CPI and employment series."},
    {"id":"sec","name":"SEC EDGAR","category":"Filings","auth":"User-Agent","state":"ready","detail":"Company facts and filings; fair-access policy applies."},
    {"id":"cftc_cot","name":"CFTC Commitments of Traders","category":"Positioning","auth":"Public files","state":"planned","detail":"Weekly positioning ingestion not yet implemented."},
    {"id":"frankfurter_reference","name":"Frankfurter reference rates","category":"Gold / FX reference","auth":"No API key","state":"ready","detail":"Daily reference mid-rates for XAU/USD and selected FX pairs; not live or executable quotes."},
    {"id":"gold_reference","name":"Gold reference pricing","category":"Metals","auth":"No API key","state":"ready","detail":"Daily XAU/USD reference rate per troy ounce; not an intraday spot quote."},
    {"id":"twelve_data","name":"Twelve Data","category":"Gold / FX market data","auth":"API key + public display licence","state":"blocked","detail":"REST quote and candle adapter available; public display remains disabled until the correct licence is confirmed."},
    {"id":"xauusd_fx","name":"XAUUSD / FX quote stream","category":"Market data","auth":"Licensed provider","state":"blocked","detail":"No licensed real-time feed is currently enabled. No synthetic prices are shown."},
    {"id":"news","name":"Licensed news and calendar","category":"News","auth":"Provider dependent","state":"planned","detail":"No news is fabricated or republished without rights."},
]

def wrap(provider: str, source: str, data, status="historical", note=None):
    return {"provider":provider,"source_url":source,"retrieved_at":datetime.now(timezone.utc).isoformat(),
            "status":status,"data":data,"note":note}

@router.get("/providers")
async def providers():
    items = [dict(item) for item in PROVIDERS]
    market = next(item for item in items if item["id"] == "twelve_data")
    if TwelveDataProvider.configured():
        market["state"] = "ready"
        market["detail"] = "REST quote and historical candle adapter enabled; freshness is checked on each quote."
    elif settings.twelve_data_api_key:
        market["detail"] = "API key detected, but public display remains disabled until the applicable redistribution licence is confirmed."
    return {"items": items, "count": len(items)}

@router.get("/markets/instruments")
async def instruments():
    return {"items":[
        {"symbol":"XAUUSD","name":"Gold / US Dollar","class":"Metals","quote_status":"unavailable"},
        {"symbol":"EURUSD","name":"Euro / US Dollar","class":"FX","quote_status":"unavailable"},
        {"symbol":"GBPUSD","name":"British Pound / US Dollar","class":"FX","quote_status":"unavailable"},
        {"symbol":"USDJPY","name":"US Dollar / Japanese Yen","class":"FX","quote_status":"unavailable"},
        {"symbol":"DXY","name":"US Dollar Index","class":"Index","quote_status":"unavailable"},
        {"symbol":"BTCUSD","name":"Bitcoin / US Dollar","class":"Crypto","quote_status":"unavailable"},
    ]}

@router.get("/markets/reference/{symbol}")
async def market_reference(symbol: str):
    symbol = symbol.upper()
    if symbol not in REFERENCE_SYMBOLS:
        raise HTTPException(404, "No reference-rate series is available for this instrument")
    try:
        data = await FrankfurterProvider().latest(symbol)
        return wrap("frankfurter_reference", "https://frankfurter.dev/", data, "reference",
                    "Daily reference mid-rate, not a live broker quote. No bid/ask, execution price or intraday freshness is implied.")
    except ProviderError as exc:
        raise HTTPException(502, str(exc))


@router.get("/markets/reference-history/{symbol}")
async def market_reference_history(symbol: str, days: int = Query(90, ge=2, le=730)):
    symbol = symbol.upper()
    if symbol not in REFERENCE_SYMBOLS:
        raise HTTPException(404, "No reference-rate history is available for this instrument")
    end_date = date.today()
    start_date = end_date - timedelta(days=days)
    try:
        data = await FrankfurterProvider().history(symbol, start_date.isoformat(), end_date.isoformat())
        return wrap("frankfurter_reference", "https://frankfurter.dev/", data, "reference_history",
                    "Daily reference observations only. Weekends and holidays may have no new observation; this is not intraday market history.")
    except ProviderError as exc:
        raise HTTPException(502, str(exc))


@router.get("/markets/quote/{symbol}")
async def quote(symbol: str):
    symbol = symbol.upper()
    supported = {"XAUUSD","EURUSD","GBPUSD","USDJPY","DXY","BTCUSD"}
    if symbol not in supported:
        raise HTTPException(404, "Unknown instrument")
    if symbol in TWELVE_SYMBOLS and TwelveDataProvider.configured():
        try:
            data = await TwelveDataProvider().quote(symbol)
            return wrap("twelve_data", "https://twelvedata.com/docs", data, data["provider_status"],
                        "Provider quote, not a broker-executable bid/ask guarantee.")
        except ProviderError as exc:
            raise HTTPException(503, str(exc))
    return wrap("unconfigured", "", {"symbol":symbol,"price":None,"change":None,"bid":None,"ask":None},
                "unavailable", "Configure a licensed real-time market-data provider. No quote has been fabricated.")

@router.get("/macro/fred/{series_id}")
async def fred(series_id: str, limit: int = Query(100, ge=1, le=1000)):
    try:
        data = await FREDProvider().observations(series_id, limit)
        return wrap("fred","https://fred.stlouisfed.org/docs/api/fred/",data)
    except ProviderError as exc:
        raise HTTPException(503,str(exc))

@router.get("/macro/ecb/{flow}/{key}")
async def ecb(flow: str, key: str, start_period: str | None = None):
    try:
        data = await ECBProvider().series(flow,key,start_period)
        return wrap("ecb","https://data.ecb.europa.eu/help/api/overview",data,"reference",
                    "ECB reference/statistical data is not an executable FX quote.")
    except ProviderError as exc:
        raise HTTPException(502,str(exc))

@router.get("/macro/treasury/{dataset}")
async def treasury(dataset: str, page_size: int = Query(100, ge=1, le=500)):
    try:
        return wrap("us_treasury","https://fiscaldata.treasury.gov/api-documentation/",
                    await TreasuryProvider().dataset(dataset,page_size))
    except ValueError as exc:
        raise HTTPException(400,str(exc))
    except ProviderError as exc:
        raise HTTPException(502,str(exc))

@router.get("/macro/eia/{route:path}")
async def eia(route: str, length: int = Query(100, ge=1, le=500)):
    try:
        return wrap("eia","https://www.eia.gov/opendata/",await EIAProvider().series(route,length))
    except (ProviderError,ValueError) as exc:
        raise HTTPException(503,str(exc))

@router.get("/macro/bls/{series_id}")
async def bls(series_id: str, start_year: int, end_year: int):
    try:
        return wrap("bls","https://www.bls.gov/developers/",
                    await BLSProvider().series(series_id,start_year,end_year))
    except (ProviderError,ValueError) as exc:
        raise HTTPException(503,str(exc))

@router.get("/company/sec/{cik}")
async def sec(cik: str):
    try:
        return wrap("sec","https://www.sec.gov/edgar/sec-api-documentation",
                    await SECProvider().company_facts(cik))
    except (ProviderError,ValueError) as exc:
        raise HTTPException(503,str(exc))


@router.get("/markets/candles/{symbol}")
async def candles(symbol: str, interval: str = "5min", outputsize: int = Query(200, ge=1, le=5000)):
    symbol = symbol.upper()
    if symbol not in TWELVE_SYMBOLS:
        raise HTTPException(404, "Unknown instrument")
    if not TwelveDataProvider.configured():
        raise HTTPException(503, "Licensed Twelve Data public-display configuration is not enabled")
    try:
        data = await TwelveDataProvider().candles(symbol, interval, outputsize)
        return wrap("twelve_data", "https://twelvedata.com/docs", data, "historical")
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    except ProviderError as exc:
        raise HTTPException(503, str(exc))


@router.get("/calendar/fred/releases")
async def fred_release_calendar(realtime_start: str | None = None, realtime_end: str | None = None, limit: int = Query(100, ge=1, le=1000)):
    if realtime_start and realtime_end and realtime_start > realtime_end:
        raise HTTPException(422, "realtime_start must be on or before realtime_end")
    try:
        data = await FREDProvider().release_dates(realtime_start, realtime_end, limit)
        return wrap("fred", "https://fred.stlouisfed.org/docs/api/fred/releases_dates.html", data, "scheduled_reference",
                    "FRED release dates are published by source agencies and may differ from the time data appears on FRED/ALFRED. This is not a licensed real-time news feed.")
    except ProviderError as exc:
        raise HTTPException(503, str(exc))


class PositionSizeRequest(BaseModel):
    account_equity: float = Field(gt=0, le=1_000_000_000_000)
    risk_percent: float = Field(gt=0, le=100)
    entry_price: float = Field(gt=0)
    stop_price: float = Field(gt=0)
    contract_size: float = Field(gt=0, description="Underlying units represented by one lot")
    quote_to_account_rate: float = Field(default=1.0, gt=0, description="Conversion rate from quote currency to account currency")
    estimated_cost_per_unit: float = Field(default=0.0, ge=0, description="Estimated round-trip fees and slippage per underlying unit, in quote currency")
    target_price: float | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def validate_prices(self):
        if self.entry_price == self.stop_price:
            raise ValueError("Entry and stop prices must be different")
        if self.target_price is not None:
            is_long = self.stop_price < self.entry_price
            if (is_long and self.target_price <= self.entry_price) or (not is_long and self.target_price >= self.entry_price):
                raise ValueError("Target must be beyond entry in the trade direction")
        return self


@router.post("/quant/position-size")
async def position_size(payload: PositionSizeRequest):
    stop_distance = abs(payload.entry_price - payload.stop_price)
    risk_budget = payload.account_equity * payload.risk_percent / 100.0
    risk_per_unit_account = (stop_distance + payload.estimated_cost_per_unit) * payload.quote_to_account_rate
    if risk_per_unit_account <= 0:
        raise HTTPException(422, "Risk per unit must be greater than zero")
    units = risk_budget / risk_per_unit_account
    lots = units / payload.contract_size
    gross_stop_loss = units * stop_distance * payload.quote_to_account_rate
    estimated_cost = units * payload.estimated_cost_per_unit * payload.quote_to_account_rate
    result = {
        "account_currency_risk_budget": round(risk_budget, 8),
        "stop_distance_price": round(stop_distance, 10),
        "units": round(units, 8),
        "lots": round(lots, 8),
        "gross_stop_loss_account_currency": round(gross_stop_loss, 8),
        "estimated_cost_account_currency": round(estimated_cost, 8),
        "total_estimated_risk_account_currency": round(gross_stop_loss + estimated_cost, 8),
        "notional_account_currency": round(units * payload.entry_price * payload.quote_to_account_rate, 8),
        "assumptions": {
            "contract_size_underlying_units_per_lot": payload.contract_size,
            "quote_to_account_conversion_rate": payload.quote_to_account_rate,
            "estimated_cost_per_unit_quote_currency": payload.estimated_cost_per_unit,
            "costs_included": True,
            "leverage_and_margin_not_assessed": True,
        },
    }
    if payload.target_price is not None:
        reward_distance = abs(payload.target_price - payload.entry_price)
        result["reward_to_risk"] = round(reward_distance / (stop_distance + payload.estimated_cost_per_unit), 6)
        result["potential_gross_reward_account_currency"] = round(units * reward_distance * payload.quote_to_account_rate, 8)
    else:
        result["reward_to_risk"] = None
        result["potential_gross_reward_account_currency"] = None
    return {"status": "calculated", "method": "risk_budget / (stop_distance + estimated_cost_per_unit)", "data": result}
