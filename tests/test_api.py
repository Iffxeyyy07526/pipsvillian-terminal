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
