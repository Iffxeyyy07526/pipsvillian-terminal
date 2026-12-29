from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_provider_registry():
    r = client.get("/api/v1/providers")
    assert r.status_code == 200
    ids = {x["id"] for x in r.json()["items"]}
    assert {"fred","ecb","us_treasury","eia","bls","sec","cftc_cot","xauusd_fx"} <= ids

def test_instruments():
    r = client.get("/api/v1/markets/instruments")
    assert r.status_code == 200
    gold = next(x for x in r.json()["items"] if x["symbol"] == "XAUUSD")
    assert gold["quote_status"] == "unavailable"

def test_no_fabricated_quote():
    r = client.get("/api/v1/markets/quote/XAUUSD")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "unavailable"
    assert data["data"]["price"] is None

def test_invalid_treasury_dataset_rejected():
    r = client.get("/api/v1/macro/treasury/arbitrary")
    assert r.status_code == 400

def test_unknown_symbol_rejected():
    r = client.get("/api/v1/markets/quote/UNKNOWN")
    assert r.status_code == 404

def test_frontend_is_served():
    r = client.get('/')
    assert r.status_code == 200
    assert 'PIPSVILLIAN TERMINAL' in r.text
    assert 'name="viewport"' in r.text

def test_service_worker_is_scoped_to_app():
    r = client.get('/sw.js')
    assert r.status_code == 200
    assert r.headers['service-worker-allowed'] == '/'
    assert 'pipsvillian-shell' in r.text


def test_position_size_calculation_is_explicit_and_cost_aware():
    r = client.post('/api/v1/quant/position-size', json={'account_equity':10000,'risk_percent':1,'entry_price':3000,'stop_price':2990,'target_price':3030,'contract_size':100,'quote_to_account_rate':1,'estimated_cost_per_unit':0.1})
    assert r.status_code == 200
    data = r.json()['data']
    assert data['account_currency_risk_budget'] == 100
    assert data['units'] == 9.9009901
    assert data['lots'] == 0.0990099
    assert data['total_estimated_risk_account_currency'] == 100
    assert data['reward_to_risk'] == 2.970297

def test_position_size_rejects_equal_entry_and_stop():
    r = client.post('/api/v1/quant/position-size', json={'account_equity':10000,'risk_percent':1,'entry_price':3000,'stop_price':3000,'contract_size':100})
    assert r.status_code == 422

def test_position_size_rejects_target_on_wrong_side():
    r = client.post('/api/v1/quant/position-size', json={'account_equity':10000,'risk_percent':1,'entry_price':3000,'stop_price':2990,'target_price':2980,'contract_size':100})
    assert r.status_code == 422

def test_calendar_requires_fred_key(monkeypatch):
    from app.core.config import settings
    monkeypatch.setattr(settings, "fred_api_key", None)
    assert client.get('/api/v1/calendar/fred/releases').status_code == 503

def test_twelve_data_public_display_is_disabled_without_licence(monkeypatch):
    from app.core.config import settings
    monkeypatch.setattr(settings, "twelve_data_api_key", "test-key")
    monkeypatch.setattr(settings, "twelve_data_public_display_license", False)
    r = client.get('/api/v1/markets/quote/XAUUSD')
    assert r.status_code == 200 and r.json()['status'] == 'unavailable'
    assert r.json()['data']['price'] is None

def test_twelve_data_quote_adapter_normalizes_live_quote(monkeypatch):
    from datetime import datetime, timezone
    from app.core.config import settings
    from app.providers.twelve_data import TwelveDataProvider
    monkeypatch.setattr(settings, "twelve_data_api_key", "test-key")
    monkeypatch.setattr(settings, "twelve_data_public_display_license", True)
    monkeypatch.setattr(settings, "twelve_data_stale_seconds", 120)
    async def fake_request(self, path="", *, params=None, headers=None, method="GET", json_body=None):
        return {"symbol":"XAU/USD","close":"3012.45","bid":"3012.40","ask":"3012.50","timestamp":int(datetime.now(timezone.utc).timestamp())}
    monkeypatch.setattr(TwelveDataProvider, "request_json", fake_request)
    r = client.get('/api/v1/markets/quote/XAUUSD')
    assert r.status_code == 200
    body = r.json()
    assert body['provider'] == 'twelve_data' and body['status'] == 'live'
    assert body['data']['price'] == 3012.45 and body['data']['bid'] == 3012.4 and body['data']['ask'] == 3012.5

def test_twelve_data_candles_validate_interval(monkeypatch):
    from app.core.config import settings
    monkeypatch.setattr(settings, "twelve_data_api_key", "test-key")
    monkeypatch.setattr(settings, "twelve_data_public_display_license", True)
    assert client.get('/api/v1/markets/candles/XAUUSD?interval=7min').status_code == 422


def test_twelve_data_stale_quote_suppresses_price(monkeypatch):
    from app.core.config import settings
    from app.providers.twelve_data import TwelveDataProvider
    monkeypatch.setattr(settings, "twelve_data_api_key", "test-key")
    monkeypatch.setattr(settings, "twelve_data_public_display_license", True)
    monkeypatch.setattr(settings, "twelve_data_stale_seconds", 30)
    async def fake_request(self, path="", *, params=None, headers=None, method="GET", json_body=None):
        return {"symbol":"XAU/USD","close":"3012.45","bid":"3012.40","ask":"3012.50","timestamp":1}
    monkeypatch.setattr(TwelveDataProvider, "request_json", fake_request)
    body = client.get('/api/v1/markets/quote/XAUUSD').json()
    assert body['status'] == 'stale'
    assert body['data']['price'] is None
    assert body['data']['bid'] is None and body['data']['ask'] is None


def test_health_reports_release_version():
    r = client.get('/health')
    assert r.json()['version'] == '0.2.0'


def test_daily_reference_quote_is_explicitly_non_tradable(monkeypatch):
    from app.providers.frankfurter import FrankfurterProvider
    async def fake_request(self, path="", *, params=None, headers=None, method="GET", json_body=None):
        return {"date":"2026-12-28","base":"XAU","quote":"USD","rate":4321.25}
    monkeypatch.setattr(FrankfurterProvider, "request_json", fake_request)
    r = client.get("/api/v1/markets/reference/XAUUSD")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "reference"
    assert body["data"]["price"] == 4321.25
    assert body["data"]["rate_type"] == "daily_reference_mid"
    assert body["data"]["is_tradable_quote"] is False
    assert body["data"]["bid"] is None and body["data"]["ask"] is None


def test_daily_reference_rejects_unknown_symbol():
    assert client.get("/api/v1/markets/reference/UNKNOWN").status_code == 404


def test_daily_reference_history_sorts_and_normalizes(monkeypatch):
    from app.providers.frankfurter import FrankfurterProvider
    async def fake_request(self, path="", *, params=None, headers=None, method="GET", json_body=None):
        return [
            {"date":"2026-12-27","base":"XAU","quote":"USD","rate":4300},
            {"date":"2026-12-26","base":"XAU","quote":"USD","rate":4290},
        ]
    monkeypatch.setattr(FrankfurterProvider, "request_json", fake_request)
    r = client.get("/api/v1/markets/reference-history/XAUUSD?days=30")
    assert r.status_code == 200
    assert r.json()["data"]["candles"] == [
        {"date":"2026-12-26","close":4290.0},
        {"date":"2026-12-27","close":4300.0},
    ]


def test_reference_history_days_are_bounded():
    assert client.get("/api/v1/markets/reference-history/XAUUSD?days=900").status_code == 422


def test_security_headers_are_present():
    response = client.get("/health")
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["referrer-policy"] == "strict-origin-when-cross-origin"


def test_reference_data_mounts_have_real_dom_targets():
    response = client.get("/")
    html = response.text
    assert 'id="market-cards"' in html
    assert 'id="chart-area"' in html
    assert 'id="instrument-table"' in html


def test_market_data_script_is_cached_by_service_worker():
    response = client.get("/sw.js")
    assert "/assets/market-data.js" in response.text


def test_frontend_static_assets_are_served():
    for path in ["/assets/styles.css", "/assets/app.js", "/assets/market-data.js", "/assets/manifest.webmanifest", "/assets/icon.svg"]:
        response = client.get(path)
        assert response.status_code == 200, path
        assert response.content
