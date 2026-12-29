# Product status — v0.2.0

## Implemented and validated
- Responsive dark terminal shell with Overview, Markets, Macro, News & Calendar, Quant Lab, Watchlist and Settings views.
- Server-side adapters for FRED, ECB Data Portal, US Treasury Fiscal Data, EIA, BLS and SEC EDGAR.
- Twelve Data REST quote and historical-candle adapter for XAUUSD and selected FX/crypto symbols, gated by public-display licence confirmation.
- Frankfurter daily reference mid-rates for XAU/USD and selected FX pairs, with bounded daily history and explicit non-tradable metadata.
- Public market-data display requires both a server-side API key and an explicit licence-confirmation flag; the default is disabled.
- Quote freshness is evaluated from provider timestamps. Stale quotes suppress price, bid and ask fields.
- Responsive market cards, instrument directory, watchlist quote refresh and XAUUSD chart rendering using either licensed intraday candles or daily reference history.
- Corrected missing DOM mount points that previously prevented market cards, instrument table and chart rendering.
- Baseline browser security headers and service-worker caching for the market-data client.
- FRED release-date reference endpoint and UI; explicitly not a newswire and not a guarantee of exact publication times.
- Cost-aware position-sizing API and UI with explicit contract size, quote-to-account conversion and estimated per-unit costs.
- GitHub Actions CI: Python tests, Python compile check, JavaScript syntax checks and Docker build.
- GitHub Actions validates Python tests, compile checks, JavaScript syntax and Docker image build. The current PR run is pending final Docker completion.

## Still outstanding
- Daily reference rates are not real-time prices, broker bid/ask or executable quotes. They are useful for macro context only.
- Licensed commercial market-data agreement and API credentials for public live quotes.
- Continuous WebSocket streaming and multi-instance cache / rate-limit controls.
- CFTC COT ingestion, a licensed newswire and a richer event calendar.
- Authenticated multi-user accounts, Supabase persistence, watchlists, alerts and audit events.
- Backtesting engine, market statistics and AI research layer with citations and quotas.
- Native Android packaging and push notifications; current web app is PWA-ready, not a signed APK/AAB.
- Vercel project linking/deployment, production secrets, monitoring, security review and load testing.
- Broker execution is deliberately out of scope.

## Acceptance rule
A feature is complete only after code, tests, documented data rights, observable failure states and responsive UI are present. A visible placeholder is not counted as an integration.
