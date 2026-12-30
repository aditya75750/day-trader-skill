# Trading Analysis System - Project Roadmap and Status

## Goal

Build a research and analysis toolkit for cryptocurrency and Indian equities (NSE/BSE), supporting scalping, intraday, and swing-trading research without enabling live-money order execution.

## Current implementation status

### Implemented on `feature/analysis-risk-engine`

- Read-only public Binance Spot OHLCV candle retrieval.
- EMA, RSI, MACD, ATR, and session VWAP helper calculations.
- Candle validation, stale-data warnings, and descriptive indicator snapshots.
- Hypothetical entry/stop-loss/target and position-sizing calculations.
- Risk-fraction guardrails and optional notional caps.
- Baseline historical backtesting with next-candle-open fills, fees, slippage, and performance metrics.
- In-memory paper broker for simulated long-only trades and fee-aware P&L.
- Unit tests and a GitHub Actions test workflow.

These components are a development prototype. Passing unit tests alone does not establish strategy profitability, data-feed correctness for every market, or production readiness.

## Not yet implemented

1. **NSE/BSE market data:** choose and integrate a licensed provider after verifying exchange coverage, permissions, costs, delay status, history, and API limits.
2. **Broader backtesting:** add shorting, lot/tick sizes, corporate actions, spreads, realistic fills, funding/taxes where applicable, and portfolio-level risk.
3. **Persistent paper trading:** add durable trade storage, replay, audit trail, and reconciliation of simulated fills.
4. **Dashboard:** build a responsive interface for watchlists, charts, analysis, alerts, and paper-trading reports.
5. **Independent validation:** test data quality, edge cases, strategy assumptions, and paper-trading performance over a meaningful period.

## Market-specific requirements

- Crypto trades 24/7 and varies by exchange, pair, fees, liquidity, and market rules.
- NSE/BSE require India-specific instrument identifiers, trading sessions, holidays, corporate actions, and provider licensing checks.
- Do not assume a crypto symbol, timestamp, or session convention applies to Indian equities.
- Treat real-time, delayed, and end-of-day data distinctly.

## Safety and privacy rules

1. Keep market data read-only during development.
2. Do not add broker credentials or account permissions to the current prototype.
3. Never commit secrets, API keys, tokens, passwords, or personal credentials.
4. Keep live order execution disabled.
5. Label analysis as descriptive research, not a prediction or instruction.
6. Require a separate design review, independent testing, security review, and explicit approval before any future execution feature.
7. Backtest and paper-trade before considering any future live use; past performance does not guarantee future results.

## Scope statement

This repository currently contains a research prototype, not a complete or production-validated Crypto + NSE/BSE trading platform. NSE/BSE live data, a user-facing dashboard, persistent paper-trading storage, and production validation remain future work.
