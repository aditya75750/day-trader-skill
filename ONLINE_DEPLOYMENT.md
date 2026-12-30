# Online deployment — AstraTrade Research Terminal

## What this app does
- Binance public Spot candles (read-only)
- NSE/BSE candles and quote through Upstox API V3 (read-only)
- EMA, RSI, MACD and ATR chart panels
- ATR-based hypothetical stop/target/position sizing
- EMA crossover historical backtest with next-candle-open fills
- In-memory paper broker simulation

## Deploy on Streamlit Community Cloud
1. Push this branch to GitHub.
2. Open https://share.streamlit.io/ and sign in with GitHub.
3. Select repository `aditya75750/day-trader-skill`.
4. Select branch `feature/online-trading-terminal`.
5. Set main file path to `dashboard.py`.
6. In app Settings → Secrets, add:
   ```toml
   APP_PASSWORD = "use-a-long-unique-password"
   UPSTOX_ACCESS_TOKEN = "paste-your-own-upstox-token-here"
   ```
   Only add UPSTOX_ACCESS_TOKEN if using NSE/BSE. Do not commit secrets to GitHub or paste them into chat.
7. Deploy. Open the generated Streamlit URL and sign in with APP_PASSWORD.

## Local run
Install Python 3.11 and dependencies:
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
py -3.11 -m pip install -r requirements-dashboard.txt
`$env:APP_PASSWORD = "your-local-password"
`$env:UPSTOX_ACCESS_TOKEN = "your-upstox-token"
py -3.11 -m streamlit run dashboard.py
```

## Security and limitations
- The app has a shared-password gate; this is not multi-user identity management or MFA.
- Store secrets only in the hosting provider's secret manager.
- Binance integration is public Spot market data only.
- NSE/BSE requires a valid Upstox access token and valid instrument key.
- Paper broker state is in-memory and resets when the session ends; it is not a persistent ledger.
- The app contains no live order submission functionality. Do not add broker order permissions.
- Historical backtests are simplified, long-only and fixed-quantity. They are not predictions.
