"""Read-only Binance Spot market-data client.

Only public GET requests are made. No credentials, account endpoints, or order
placement are implemented.
"""
from __future__ import annotations

import argparse
import json
import re
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any

BASE_URL = "https://api.binance.com/api/v3/klines"
INTERVALS = {
    "1m", "3m", "5m", "15m", "30m",
    "1h", "2h", "4h", "6h", "8h", "12h",
    "1d", "3d", "1w", "1M",
}
_SYMBOL = re.compile(r"^[A-Z0-9]{5,20}$")


def validate_request(symbol: str, interval: str, limit: int) -> None:
    if not _SYMBOL.fullmatch(symbol):
        raise ValueError("symbol must be 5-20 uppercase letters/digits, e.g. BTCUSDT")
    if interval not in INTERVALS:
        raise ValueError(f"unsupported interval: {interval}")
    if isinstance(limit, bool) or not 1 <= limit <= 1000:
        raise ValueError("limit must be an integer from 1 to 1000")


def normalize_klines(rows: list[list[Any]]) -> list[dict[str, Any]]:
    candles = []
    for row in rows:
        if len(row) < 6:
            raise ValueError("unexpected kline row shape")
        candles.append({
            "open_time": datetime.fromtimestamp(int(row[0]) / 1000, tz=timezone.utc).isoformat(),
            "open": float(row[1]),
            "high": float(row[2]),
            "low": float(row[3]),
            "close": float(row[4]),
            "volume": float(row[5]),
            "close_time": datetime.fromtimestamp(int(row[6]) / 1000, tz=timezone.utc).isoformat()
            if len(row) > 6 else None,
            "source": "binance_spot_public",
        })
    return candles


def fetch_klines(symbol: str = "BTCUSDT", interval: str = "1h", limit: int = 100,
                 timeout: float = 10.0) -> list[dict[str, Any]]:
    validate_request(symbol, interval, limit)
    query = urllib.parse.urlencode({
        "symbol": symbol, "interval": interval, "limit": limit,
    })
    request = urllib.request.Request(
        f"{BASE_URL}?{query}",
        headers={"User-Agent": "day-trader-skill-readonly/0.1"},
        method="GET",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if not isinstance(payload, list):
        raise RuntimeError(f"market-data provider returned an error: {payload}")
    return normalize_klines(payload)


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch public Binance Spot candles (read-only).")
    parser.add_argument("--symbol", default="BTCUSDT")
    parser.add_argument("--interval", default="1h", choices=sorted(INTERVALS))
    parser.add_argument("--limit", type=int, default=100)
    args = parser.parse_args()
    print(json.dumps(fetch_klines(args.symbol, args.interval, args.limit), indent=2))


if __name__ == "__main__":
    main()
