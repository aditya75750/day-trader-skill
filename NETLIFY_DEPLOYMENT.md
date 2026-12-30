# AstraTrade Netlify deployment

## What this release is

A static, responsive trading-research website with Netlify Functions for read-only market data. It includes Binance public Spot candles, optional Upstox historical candles, EMA/RSI/ATR/MACD observations, a hypothetical ATR position planner, a simplified long-only EMA crossover simulation, and an in-memory paper ledger.

**It does not place, modify, or cancel real orders.** It is not a broker terminal and does not claim predictive accuracy. Backtest results are historical simulations and do not establish future performance.

## Deploy to Netlify

1. Push/select branch `feature/netlify-astratrade` in GitHub.
2. In Netlify choose **Add new site → Import an existing project → GitHub**.
3. Select `aditya75750/day-trader-skill` and branch `feature/netlify-astratrade`.
4. Build command: leave empty. Publish directory: `public`.
5. Add environment variables in Site configuration → Environment variables:
   - `APP_PASSWORD`: a unique, long password for the website.
   - `SESSION_SECRET`: a separate random secret (recommended).
   - `UPSTOX_ACCESS_TOKEN`: optional; needed only for India market data. Keep it server-side in Netlify, never in browser code or GitHub.
6. Deploy. Open the Netlify URL and log in using `APP_PASSWORD`.

## Market data

- Crypto: public Binance Spot klines, no Binance account key.
- India: Upstox V3 historical candles. Enter a valid Upstox instrument key such as the format `NSE_EQ|...` or `BSE_EQ|...`. Access token must be configured in Netlify.
- The website fetches data only when the user clicks **Load market data**. It is not a WebSocket stream. Check provider permissions, exchange data terms, instrument key and token expiry.

## Security and limitations

- Market data functions require an HMAC-signed session token; tokens expire after eight hours.
- API secrets remain in Netlify function environment variables and are not returned to the browser.
- Add Netlify rate limiting / WAF protection to the login function before public production use. Use a strong password and rotate secrets if exposed.
- This is not an audited authentication system. It does not provide user accounts, MFA, durable server-side sessions, broker custody or trade execution.
- Paper ledger is browser-memory only and resets on refresh. Do not use it as a permanent trading journal.
- Indicator observations are not buy/sell instructions. Position sizing excludes fees, slippage, lot/tick rules, funding and market impact. Backtest is simplified and not independently validated.

## Local development

Requires Node.js 20+.

```powershell
npm install
$env:APP_PASSWORD = "use-a-local-test-password"
$env:SESSION_SECRET = "use-a-different-local-secret"
npx netlify dev
```

Run the offline function tests:

```powershell
node --test tests/netlify-functions.test.mjs
node --check public/app.js
node --check netlify/functions/session.mjs
node --check netlify/functions/crypto.mjs
node --check netlify/functions/india.mjs
```

Never commit local secrets, `.env`, or Netlify tokens.
