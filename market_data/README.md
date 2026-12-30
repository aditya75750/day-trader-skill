# Multi-market trading analysis prototype

This branch adds a research-only foundation for crypto and future NSE/BSE analysis. It is not a production trading platform and does not connect to a broker or place orders.

## Implemented

- **Crypto market data:** read-only public Binance Spot OHLCV klines. No API key or account permission is needed.
- **Indicators:** EMA, RSI, MACD, ATR, and session VWAP helper calculations.
- **Analysis:** normalized candle validation, stale-data warnings, trend observations, and timestamped indicator snapshots.
- **Trade planning:** hypothetical long/short entry, stop-loss, reward/risk targets, and position-size calculations from explicit inputs.
- **Risk controls:** configurable risk fraction and optional notional caps. Outputs are theoretical and exclude some real-world costs and exchange constraints.
- **Backtesting:** deterministic long/flat baseline with next-candle-open execution after a completed signal, fees, slippage, trade ledger, return, win rate, profit factor, and drawdown reporting.
- **Paper trading:** in-memory simulated long-only broker with fee accounting and a trade ledger. State is not persisted after the process exits.
- **Tests:** standard-library unittest suite, also configured in GitHub Actions.

## Quick start

Requires Python 3.10+.

Run all tests:

```bash
python -m unittest discover -s tests -v
```

Get a read-only BTC/USDT technical snapshot:

```bash
python -m market_data.analyze --symbol BTCUSDT --interval 1h --limit 200
```

You can change the interval, for example `5m`, `15m`, `1h`, `4h`, or `1d`, subject to provider support.

## Core Python interfaces

- `market_data.analysis.build_analysis(...)`: validate candles and create a descriptive indicator snapshot.
- `market_data.risk_plan.build_trade_plan(...)`: calculate hypothetical entry/stop/targets and position sizing from explicit inputs.
- `market_data.trade_plan.build_trade_plan(...)`: calculate an ATR-based hypothetical plan.
- `market_data.backtest.run_backtest(candles, signals, ...)`: run a long/flat historical simulation. Signals are 0 (flat) or 1 (long), one per candle.
- `market_data.paper_trading.PaperBroker(...)`: simulate a paper buy/sell using caller-supplied fill prices.

See the module docstrings and unit tests for parameter details and examples.

## Not implemented / not validated

- No live order execution, broker connection, exchange account access, or fund transfer.
- No licensed NSE/BSE data adapter yet. See `INDIA_EQUITIES_PROVIDER.md` before selecting a compliant vendor.
- No browser/mobile dashboard, persistent paper-trading database, alerting service, or multi-user authentication.
- Backtesting is a baseline long-only, fixed-quantity simulator; it does not model shorting, leverage, partial fills, market impact, funding, taxes, exchange lot/tick sizes, or portfolio-level exposure.
- Paper trading is in-memory, long-only, and uses simulated prices supplied by the caller.
- Strategy profitability, data correctness across all instruments, and production reliability have not been established.

## Privacy and safety

- The included market-data client uses public read-only endpoints.
- Do not put API keys, passwords, access tokens, broker credentials, or personal information in source code, commits, logs, or screenshots.
- A private GitHub repository is not a secrets vault. If a secret is ever committed, revoke/rotate it; deleting the visible file alone is insufficient.
- Do not use research outputs as financial instructions. Historical performance does not guarantee future results.
- Live trading must remain disabled unless a separate, reviewed implementation is explicitly approved after independent testing and compliance checks.

## India equities

No live NSE/BSE feed is claimed in this version. Select a licensed provider and verify exchange coverage, data rights, delay status, historical depth, rate limits, and corporate-action handling before implementing an adapter. Details are in `INDIA_EQUITIES_PROVIDER.md`.
