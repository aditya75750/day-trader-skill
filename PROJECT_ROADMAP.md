# Trading Analysis System — Project Roadmap

## Goal

Extend the existing Day Trader Skill project into a research and analysis toolkit for:
- Cryptocurrency markets
- Indian equities listed on NSE and BSE

This roadmap is planning documentation only. It does not enable live trading, place orders, or change the existing trading skills.

## Current project assessment

The repository is based on a US-market-oriented workflow. The current README and skill descriptions reference US-market data and concepts such as Yahoo Finance, Nasdaq listings, SEC filings, US market sessions, and Alpaca paper-trading integration.

These assumptions should not be reused unchanged for crypto or Indian markets. Each skill should be audited individually before adaptation.

## Proposed phases

### Phase 1 — Repository audit and architecture
- Inventory all 11 existing skills, their inputs, outputs, dependencies, and market assumptions.
- Identify shared utilities versus US-specific logic.
- Preserve the original skills and add market-specific modules rather than making destructive replacements.
- Document setup instructions and supported data sources.

### Phase 2 — Cryptocurrency research support
- Add exchange-agnostic market-data interfaces, starting with public/read-only endpoints.
- Support OHLCV candles, order-book snapshots where available, trading pairs, and exchange metadata.
- Add configurable timeframes and indicators such as moving averages, RSI, MACD, ATR, and volume analysis.
- Account for 24/7 markets, exchange-specific symbols, fees, slippage, and liquidity.
- Do not store exchange secrets or request trading permissions for the initial version.

### Phase 3 — India equity research support
- Add NSE/BSE symbol and instrument mapping.
- Model Indian market sessions, holidays, corporate actions, and exchange-specific data limitations.
- Select a compliant market-data provider before implementation; do not assume unrestricted exchange data access.
- Add India-specific watchlists, sector grouping, and market news sources.
- Keep NSE and BSE instruments distinct where their identifiers or liquidity differ.

### Phase 4 — Analysis and risk engine
- Standardize analysis output: instrument, timeframe, trend, supporting evidence, invalidation level, risk/reward, and data timestamp.
- Add position-sizing examples and configurable risk limits.
- Clearly label signals as research observations, not guaranteed predictions.
- Include data-quality checks and stale-data warnings.

### Phase 5 — Backtesting and paper trading
- Build historical-data validation and repeatable backtests.
- Include fees, slippage, spreads, liquidity constraints, and survivorship/look-ahead-bias checks.
- Paper trade before considering any live execution.
- Compare results against simple baselines and report drawdown, win rate, expectancy, and risk-adjusted performance.

### Phase 6 — Mobile-friendly dashboard
- Create watchlists for crypto and NSE/BSE instruments.
- Show charts, indicators, analysis summaries, alerts, and paper-trading results.
- Display data source and last-updated time.
- Make the interface responsive for Android browsers.

## Safety and implementation rules

1. Start with read-only market data and analysis.
2. Never enable live order placement by default.
3. Never commit API keys, exchange secrets, tokens, or personal credentials.
4. Use environment variables or a secure secret manager for any future credentials.
5. Require explicit review and separate approval before adding any execution capability.
6. Test strategies with historical data and paper trading; past performance does not guarantee future results.
7. Check each provider's terms, rate limits, and data licensing before integration.

## Immediate next tasks

1. Complete a file-by-file audit of the 11 skills.
2. Produce a dependency and data-source map.
3. Recommend data providers separately for crypto and India equities.
4. Implement one read-only crypto market-data prototype.
5. Add automated tests before adapting the remaining skills.

## Scope note

This file is a roadmap, not a claim that the repository already supports crypto, NSE, BSE, or production-grade trading. Those capabilities must be implemented and verified in later phases.
