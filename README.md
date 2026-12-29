# PIPSVILLIAN TERMINAL

**Gold & FX intelligence terminal — release candidate v0.2.0**

A mobile-first, dark professional market workspace with a provider-neutral FastAPI backend. It is designed to grow into a full market-intelligence product without inventing market prices or pretending that free APIs are institutional feeds.

## What's included

- Responsive terminal UI: Overview, Markets, Macro, News, Quant Lab and Settings.
- Interactive navigation, instrument selector, chart range controls, watchlist and settings.
- Server-side provider adapters: FRED, ECB Data Portal, US Treasury Fiscal Data, EIA, BLS and SEC EDGAR.
- Provider registry with integration state, credential requirements and limitations.
- Twelve Data REST quote and historical-candle adapter, gated by a server-side API key and explicit public-display licence confirmation.
- Frankfurter daily reference rates for XAU/USD and selected FX pairs, available without a key and explicitly labelled non-tradable reference data.
- Risk-based position sizing API and UI with explicit contract size, quote-currency conversion and estimated per-unit costs.
- FRED macro release-date reference endpoint (not a newswire and not an exact release-time guarantee).
- Market quote interface that intentionally returns `unavailable` until a lawful provider is configured.
- Deterministic API status and freshness metadata.
- No live trading or broker order execution.
- No mock prices, fake candles, invented news or synthetic performance claims.
- Automated CI validates Python tests, compile checks, JavaScript syntax and Docker image builds.

## Run locally

Python 3.11+:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000.

Run tests:

```bash
pytest
```

Docker:

```bash
docker build -t pipsvillian-terminal .
docker run --rm -p 8000:8000 --env-file .env pipsvillian-terminal
```

## Provider setup

Set keys in `.env` on the server only:

- `FRED_API_KEY`
- `EIA_API_KEY`
- `BLS_API_KEY` (optional; usage limits differ)
- `SEC_USER_AGENT` (meaningful app name and real contact)
- `TWELVE_DATA_API_KEY` (server-side only)
- `TWELVE_DATA_PUBLIC_DISPLAY_LICENSE=true` only after the correct public-display / redistribution licence is in place
- `TWELVE_DATA_STALE_SECONDS` (default 120; minimum effective threshold 30 seconds)

Never expose secrets in browser code or commit `.env`.

## Data integrity policy

Each response has provider, source URL, retrieval timestamp, status and data. `historical`, `reference`, `delayed`, `live`, and `unavailable` are distinct states. A reference rate is never labelled as a tradable quote. If an upstream source fails or a key is missing, the API returns an explicit error/unavailable state; it never substitutes made-up values.

Public accessibility does not imply unlimited access or redistribution rights. Before production, verify each provider's current documentation, quotas, attribution and commercial/redistribution terms.

## API routes

- `GET /health`
- `GET /api/v1/providers`
- `GET /api/v1/markets/instruments`
- `GET /api/v1/markets/quote/{symbol}`
- `GET /api/v1/markets/candles/{symbol}?interval=5min&outputsize=200`
- `GET /api/v1/markets/reference/{symbol}`
- `GET /api/v1/markets/reference-history/{symbol}?days=90`
- `GET /api/v1/calendar/fred/releases`
- `POST /api/v1/quant/position-size`
- `GET /api/v1/macro/fred/{series_id}`
- `GET /api/v1/macro/ecb/{flow}/{key}`
- `GET /api/v1/macro/treasury/{dataset}`
- `GET /api/v1/macro/eia/{route}`
- `GET /api/v1/macro/bls/{series_id}`
- `GET /api/v1/company/sec/{cik}`

## Important limitations

This is a runnable reference-data terminal foundation, not a finished institutional terminal. Frankfurter reference rates are daily mid-rates, not real-time quotes, broker bid/ask prices or executable prices. Authenticated user accounts, persistent watchlists and alerts, CFTC COT ingestion, licensed news, continuous WebSocket quote streaming, Android packaging and deployment are still subsequent engineering work. Twelve Data public display remains disabled until the licence flag is deliberately enabled after contract confirmation. Live order execution is out of scope.
