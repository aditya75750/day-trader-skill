# Multi-market read-only market data (Phase 1)

This branch adds a deliberately small, read-only market-data foundation for the project.

## Scope
- Crypto: public Binance Spot klines endpoint (no API key and no order permissions).
- India equities: provider interface and integration checklist only. No unofficial NSE/BSE scraping or unsupported live feed is claimed.
- Trading styles: common candle data can support scalping, intraday, and swing research; strategy rules are not included yet.

## Safety
- This code only sends HTTP GET requests to retrieve public candle data.
- It cannot place orders, transfer funds, or access account balances.
- It is a prototype, not investment advice or a production trading system.
- Exchange availability, terms, local rules, rate limits, and data licensing must be checked before use.
- Do not add API keys or secrets to this repository.

## Crypto quick start

Requires Python 3.10+.

```bash
python -m unittest discover -s tests -v
python -m market_data.crypto_binance --symbol BTCUSDT --interval 1h --limit 5
```

The module uses only the Python standard library. Supported intervals and limits are validated before a request. Binance may be unavailable in some regions or at some times; if so, choose another compliant provider behind the same interface rather than bypassing restrictions.

## India equities adapter

See `INDIA_EQUITIES_PROVIDER.md`. A compliant data vendor or broker feed must be selected before implementing live NSE/BSE data. The adapter contract should normalize timestamps to Asia/Kolkata, preserve exchange and instrument identifiers, and clearly expose delayed/real-time status.

## Planned next steps
1. Add a second crypto provider behind the same interface.
2. Select a licensed Indian equities data source.
3. Add indicator calculations with deterministic unit tests.
4. Add backtesting with fees, slippage, and bias controls.
5. Add paper trading only after data validation.
