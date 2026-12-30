"""Upstox read-only NSE/BSE market-data adapter for personal use."""
from __future__ import annotations
import json, os, urllib.parse, urllib.request
from datetime import date
from typing import Any

BASE = "https://api.upstox.com"

class UpstoxDataError(RuntimeError):
    pass

def _token(token: str | None = None) -> str:
    value = token or os.getenv("UPSTOX_ACCESS_TOKEN", "")
    if not value.strip():
        raise UpstoxDataError("UPSTOX_ACCESS_TOKEN is missing. Set it locally; never commit it.")
    return value.strip()

def _get(path: str, params: dict[str, str], token: str | None = None) -> dict[str, Any]:
    request = urllib.request.Request(
        f"{BASE}{path}?{urllib.parse.urlencode(params)}",
        headers={"Authorization": f"Bearer {_token(token)}", "Accept": "application/json"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except Exception as exc:
        raise UpstoxDataError(f"Upstox market-data request failed: {exc}") from exc
    if not isinstance(payload, dict) or payload.get("status") != "success":
        raise UpstoxDataError(f"Upstox returned unsuccessful response: {payload}")
    return payload

def fetch_historical_candles(instrument_key: str, unit: str = "minutes",
    interval: int = 5, to_date: date | None = None, from_date: date | None = None,
    token: str | None = None) -> list[dict[str, Any]]:
    if not instrument_key or "|" not in instrument_key:
        raise ValueError("Use exact Upstox key, e.g. NSE_EQ|... or BSE_EQ|...")
    allowed = {"minutes": range(1,301), "hours": range(1,6), "days": (1,), "weeks": (1,), "months": (1,)}
    if unit not in allowed or interval not in allowed[unit]:
        raise ValueError("Unsupported candle unit/interval")
    end = to_date or date.today()
    path = f"/v3/historical-candle/{urllib.parse.quote(instrument_key, safe='')}/{unit}/{interval}/{end.isoformat()}"
    if from_date:
        if from_date > end:
            raise ValueError("from_date must be on or before to_date")
        path += f"/{from_date.isoformat()}"
    raw = _get(path, {}, token).get("data", {}).get("candles", [])
    rows = []
    for row in reversed(raw):
        if len(row) >= 6:
            rows.append({"open_time": str(row[0]), "open": float(row[1]), "high": float(row[2]),
                "low": float(row[3]), "close": float(row[4]), "volume": float(row[5]),
                "source": "upstox_v3_historical", "instrument_key": instrument_key})
    return rows

def fetch_live_ohlc(instrument_key: str, interval: str = "I1",
    token: str | None = None) -> dict[str, Any]:
    if not instrument_key or "|" not in instrument_key:
        raise ValueError("Use a valid Upstox instrument key")
    if interval not in {"1d", "I1", "I30"}:
        raise ValueError("interval must be 1d, I1, or I30")
    data = _get("/v3/market-quote/ohlc",
        {"instrument_key": instrument_key, "interval": interval}, token).get("data", {})
    item = data.get(instrument_key) or (next(iter(data.values())) if data else None)
    if not item:
        raise UpstoxDataError("No quote returned for this instrument key")
    return {"instrument_key": instrument_key, **item, "source": "upstox_v3_live_ohlc"}
