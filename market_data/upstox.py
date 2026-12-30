"""Read-only Upstox API V3 client for private NSE/BSE market research."""
from __future__ import annotations
import os
from datetime import date
from typing import Any
from urllib.parse import quote
import requests

BASE_URL = "https://api.upstox.com"
EXCHANGES = {"NSE": ("NSE_EQ|", "NSE_INDEX|"), "BSE": ("BSE_EQ|", "BSE_INDEX|")}
INTERVALS = {"minutes": {str(i) for i in range(1, 301)}, "hours": {str(i) for i in range(1, 6)}, "days": {"1"}}

class UpstoxAPIError(RuntimeError):
    """Sanitized provider/API error."""

def _token(token: str | None = None) -> str:
    value = token or os.getenv("UPSTOX_ACCESS_TOKEN", "")
    if not value.strip():
        raise ValueError("UPSTOX_ACCESS_TOKEN is not configured")
    return value.strip()

def _request(path: str, params: dict[str, str], token: str | None = None, session: Any = requests) -> dict[str, Any]:
    headers = {"Accept": "application/json", "Authorization": f"Bearer {_token(token)}"}
    try:
        response = session.get(f"{BASE_URL}{path}", headers=headers, params=params, timeout=15)
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        status = getattr(getattr(exc, "response", None), "status_code", None)
        raise UpstoxAPIError(f"Upstox request failed (HTTP {status or 'network error'}).") from None
    except ValueError:
        raise UpstoxAPIError("Upstox returned invalid JSON.") from None
    if not isinstance(payload, dict) or payload.get("status") != "success":
        raise UpstoxAPIError("Upstox returned an unsuccessful response.")
    return payload

def validate_instrument(exchange: str, instrument_key: str) -> None:
    exchange = exchange.upper()
    if exchange not in EXCHANGES:
        raise ValueError("exchange must be NSE or BSE")
    if not isinstance(instrument_key, str) or not instrument_key.strip():
        raise ValueError("instrument_key is required")
    if not instrument_key.startswith(EXCHANGES[exchange]):
        raise ValueError(f"instrument_key does not match {exchange}")

def fetch_ohlc_quote(exchange: str, instrument_key: str, interval: str = "1d", token: str | None = None, session: Any = requests) -> dict[str, Any]:
    validate_instrument(exchange, instrument_key)
    if interval not in {"1d", "I1", "I30"}:
        raise ValueError("quote interval must be 1d, I1, or I30")
    payload = _request("/v3/market-quote/ohlc", {"instrument_key": instrument_key, "interval": interval}, token, session)
    data = payload.get("data", {})
    if not isinstance(data, dict) or not data:
        raise UpstoxAPIError("No quote data returned for this instrument.")
    quote_data = next(iter(data.values()))
    if not isinstance(quote_data, dict):
        raise UpstoxAPIError("Unexpected quote response shape.")
    return quote_data

def fetch_historical_candles(exchange: str, instrument_key: str, unit: str, interval: str, to_date: date, from_date: date, token: str | None = None, session: Any = requests) -> list[dict[str, Any]]:
    validate_instrument(exchange, instrument_key)
    if unit not in INTERVALS or interval not in INTERVALS[unit]:
        raise ValueError("unsupported historical candle unit/interval")
    if from_date > to_date:
        raise ValueError("from_date must be on or before to_date")
    key = quote(instrument_key, safe="")
    path = f"/v3/historical-candle/{key}/{unit}/{interval}/{to_date.isoformat()}/{from_date.isoformat()}"
    payload = _request(path, {}, token, session)
    candles = payload.get("data", {}).get("candles", [])
    if not isinstance(candles, list):
        raise UpstoxAPIError("Unexpected historical candle response shape.")
    result = []
    for row in candles:
        if not isinstance(row, list) or len(row) < 6:
            raise UpstoxAPIError("Malformed historical candle received.")
        result.append({"open_time": str(row[0]), "open": float(row[1]), "high": float(row[2]), "low": float(row[3]), "close": float(row[4]), "volume": float(row[5]), "source": "upstox_api_v3", "exchange": exchange.upper(), "instrument_key": instrument_key})
    return sorted(result, key=lambda item: item["open_time"])
