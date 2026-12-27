# India equities data-provider decision (NSE/BSE)

This repository does not yet contain a live NSE/BSE data adapter. Do not treat an
unofficial website scrape or a sample symbol as a verified market feed.

## Before selecting a provider
1. Decide whether delayed data is sufficient for research or whether licensed real-time data is required.
2. Review the provider's current terms, exchange licensing, redistribution restrictions, API limits, and permitted use.
3. Confirm that the provider explicitly covers the required exchange (NSE, BSE, or both), instruments, corporate actions, and historical intervals.
4. Confirm whether access requires a broker account, subscription, or KYC.
5. Record data timestamps and whether each response is real-time, delayed, or end-of-day.

## Adapter contract
A future provider adapter should expose a function equivalent to:

```python
fetch_candles(exchange, instrument_id, interval, start, end)
```

Each normalized candle should include:
- exchange: NSE or BSE
- instrument_id and provider_symbol
- interval
- timestamp with Asia/Kolkata timezone
- open, high, low, close, volume
- data_status: realtime, delayed, or end_of_day
- source and fetched_at timestamp

## Market conventions
- Use Asia/Kolkata for display and session calculations.
- Model exchange holidays and special sessions from an authoritative source.
- Do not assume every instrument trades on both exchanges or has identical liquidity.
- Handle corporate actions and symbol changes when using historical data.

## Not implemented yet
No live feed, exchange scraping, broker connection, or order execution is provided by this phase.
