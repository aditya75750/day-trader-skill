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


## Backtesting (research only)

The first backtest engine is deliberately long-only and uses fixed quantity.
A signal is assumed to be known only after its candle closes; entries and
exits are therefore filled at the next candle's open. Fees and slippage are
applied on both sides, and any remaining position is liquidated at the final
candle close. Insufficient cash is rejected rather than silently borrowing.

Example from Python:

```python
from market_data.backtest import run_backtest

result = run_backtest(
    candles,
    signals,  # 0 = flat, 1 = long; one value per candle
    initial_cash=10_000,
    quantity=1,
    fee_rate=0.001,
    slippage_rate=0.0005,
)
print(result["net_pnl"], result["max_drawdown"], result["trade_count"])
```

This is a baseline simulator, not a validated strategy. It does not yet model
shorting, leverage, spreads, partial fills, market impact, funding, exchange
lot sizes, or portfolio-level exposure. Do not interpret a backtest result as
a forecast or use it to place live trades.
