# AstraTrade — Netlify deployment

AstraTrade is a static, responsive multi-market research terminal with Netlify Functions for server-side market-data requests. Live broker order execution is not implemented.

## Deploy to Netlify

1. Sign in to Netlify with GitHub and choose Add new site → Import an existing project.
2. Select repository aditya75750/day-trader-skill and branch feature/netlify-astratrade.
3. Set publish directory to public. Leave build command blank. netlify.toml contains this configuration.
4. Add these Netlify environment variables:
   - APP_PASSWORD: long, unique site password.
   - SESSION_SECRET: separate random secret (recommended).
   - UPSTOX_ACCESS_TOKEN: optional; needed only for India market data.
5. Deploy and open the HTTPS URL. Sign in with APP_PASSWORD.

## Data and analysis

- Crypto: public Binance Spot klines via server-side read-only GET. No Binance API key.
- NSE/BSE: Upstox V3 historical candles via server-side read-only GET. Requires valid access token and instrument key such as NSE_EQ|INE848E01016.
- User-triggered data requests; no streaming feed. Token expiry, entitlements, instrument mapping, rate limits and holidays can affect results.
- Indicators: EMA 20/50, Wilder RSI 14, ATR 14 and MACD 12/26/9.
- ATR-based hypothetical stop/target and position sizing.
- Simplified long-only EMA crossover backtest with fee/slippage assumptions.
- Browser-memory paper ledger resets on reload; CSV candle export.

## Safety limitations

No broker order placement, account/funds access or live trading functions are included. Keep all secrets in Netlify environment variables, never Git or browser code. The password gate and expiring signed token are basic private-site access, not enterprise identity management; no persistent user database or distributed rate limiter is included. Protect the Netlify account with MFA.

Indicators are descriptive, not validated predictive models. No accuracy percentage or profitable edge is established. Backtests depend on sample, fees, slippage, liquidity and execution assumptions. Independently validate before relying on results. Research software only, not investment advice.

## Local smoke test

With Node.js 20 or later:

```powershell
npm install
npm test
npx netlify dev
```

Set APP_PASSWORD and optionally SESSION_SECRET / UPSTOX_ACCESS_TOKEN in local shell or Netlify CLI environment. Never commit real secrets.
