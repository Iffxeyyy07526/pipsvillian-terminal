# Roadmap

1. **Market data:** choose an authorised XAUUSD/FX feed; implement REST + WebSocket adapter, freshness and failover without relabelling delayed data as live.
2. **Historical data:** OHLC ingestion, corporate/contract metadata, gap detection and licensing metadata.
3. **Macro/news:** CFTC COT, economic calendar, licensed news and source-attributed event impact.
4. **Quant:** deterministic risk/position sizing, indicators, backtesting with spread/commission/slippage and out-of-sample validation.
5. **AI research:** Gemini adapter after current quotas/terms verification; grounded summaries with citations; AI never computes authoritative risk or executes trades.
6. **Persistence:** PostgreSQL/Supabase schema, auth, watchlists, alerts, audit events and tenant isolation.
7. **Android:** Capacitor packaging, safe-area layouts, push notifications and offline-friendly cached views.
8. **Release:** CI, accessibility checks, API contract tests, load/security review, monitoring and deployment.
