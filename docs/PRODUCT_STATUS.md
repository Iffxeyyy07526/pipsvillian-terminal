# Product status — v0.1.0

## Implemented in this scaffold
- Responsive terminal shell and navigation.
- Overview, Markets, Macro, News, Quant Lab, Watchlist and Settings views.
- Server-side adapter modules for FRED, ECB, Treasury, EIA, BLS and SEC.
- Provider registry API.
- Explicit unavailable quote state for XAUUSD/FX.
- Macro query interaction for FRED.
- Tests for health, registry, instrument metadata, unavailable quote and validation.

## Not yet implemented
- Real-time XAUUSD/FX streaming and historical OHLC feed.
- Economic calendar and licensed news ingestion.
- CFTC COT report parser.
- Database, authentication, multi-user settings and persisted watchlists.
- Deterministic quant calculations, backtest engine and chart series.
- Gemini research layer, RAG, citations and quota management.
- Android packaging, push notifications and broker execution.
- Production deployment, monitoring, CI and security review.

## Acceptance rule
A feature is complete only after code, tests, documented data rights, observable failure states and responsive UI are all present. A visible placeholder is not counted as an integration.
