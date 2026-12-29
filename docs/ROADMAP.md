# Roadmap — v0.2.0

1. **Live market feed activation:** complete provider due diligence, secure a public-display licence, configure server-side credentials, verify live bid/ask and timestamp semantics, then add resilient WebSocket streaming and upstream quota controls. Daily XAU/USD and selected FX reference rates are now available as a separate non-tradable fallback.
2. **Market data quality:** validate candle gaps, session boundaries, precision, stale-feed behaviour, provider failover and contract metadata.
3. **Macro / positioning:** implement CFTC COT ingestion and normalize official release calendars; add licensed news only after rights and attribution are confirmed.
4. **Quant research:** add deterministic backtesting, spread/commission/slippage models, walk-forward and out-of-sample validation, drawdown and volatility statistics.
5. **Persistence / identity:** use a dedicated active Supabase project; implement auth, tenant isolation, persistent watchlists, alert rules and audit events with RLS.
6. **AI research:** add Gemini only after current API terms and quotas are verified; ground summaries in source records and citations. AI must never calculate authoritative position risk or execute trades.
7. **Android:** package the PWA with Capacitor, implement safe-area / offline behaviour, push notifications and signed release automation.
8. **Production release:** link Vercel project, configure secrets through protected environments, add monitoring, rate limits, accessibility and load/security checks.
