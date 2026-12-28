from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Query
from app.core.config import settings
from app.providers.base import ProviderError
from app.providers.fred import FREDProvider
from app.providers.ecb import ECBProvider
from app.providers.treasury import TreasuryProvider
from app.providers.eia import EIAProvider
from app.providers.bls import BLSProvider
from app.providers.sec import SECProvider

router = APIRouter()

PROVIDERS = [
    {"id":"fred","name":"Federal Reserve Economic Data","category":"Macro","auth":"API key","state":"ready","detail":"US macroeconomic time series."},
    {"id":"ecb","name":"European Central Bank Data Portal","category":"FX reference","auth":"Public access","state":"ready","detail":"Reference rates and statistics, not executable quotes."},
    {"id":"us_treasury","name":"US Treasury Fiscal Data","category":"Macro","auth":"Public access","state":"ready","detail":"Debt, cash and fiscal datasets."},
    {"id":"eia","name":"US Energy Information Administration","category":"Commodities","auth":"API key","state":"ready","detail":"Energy supply and inventory statistics."},
    {"id":"bls","name":"US Bureau of Labor Statistics","category":"Macro","auth":"Optional key","state":"ready","detail":"Labour, CPI and employment series."},
    {"id":"sec","name":"SEC EDGAR","category":"Filings","auth":"User-Agent","state":"ready","detail":"Company facts and filings; fair-access policy applies."},
    {"id":"cftc_cot","name":"CFTC Commitments of Traders","category":"Positioning","auth":"Public files","state":"planned","detail":"Weekly positioning ingestion not yet implemented."},
    {"id":"gold_reference","name":"Gold reference pricing","category":"Metals","auth":"Provider dependent","state":"planned","detail":"Reference candidates require current terms and freshness verification."},
    {"id":"xauusd_fx","name":"XAUUSD / FX quote stream","category":"Market data","auth":"Licensed provider","state":"blocked","detail":"No real-time quote feed configured. No synthetic prices are shown."},
    {"id":"news","name":"Licensed news and calendar","category":"News","auth":"Provider dependent","state":"planned","detail":"No news is fabricated or republished without rights."},
]

def wrap(provider: str, source: str, data, status="historical", note=None):
    return {"provider":provider,"source_url":source,"retrieved_at":datetime.now(timezone.utc).isoformat(),
            "status":status,"data":data,"note":note}

@router.get("/providers")
async def providers():
    return {"items": PROVIDERS, "count": len(PROVIDERS)}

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

@router.get("/markets/quote/{symbol}")
async def quote(symbol: str):
    symbol = symbol.upper()
    supported = {"XAUUSD","EURUSD","GBPUSD","USDJPY","DXY","BTCUSD"}
    if symbol not in supported:
        raise HTTPException(404, "Unknown instrument")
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
