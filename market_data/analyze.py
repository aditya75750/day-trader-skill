"""Command-line descriptive analysis of public Binance Spot candles.

This tool is read-only. It prints indicator observations and data-quality
warnings; it does not generate orders or personalized trade instructions.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone

from market_data.analysis import build_analysis
from market_data.crypto_binance import fetch_klines


def analyze_symbol(symbol: str, interval: str, limit: int, max_age_seconds: float) -> dict:
    candles = fetch_klines(symbol=symbol, interval=interval, limit=limit)
    return build_analysis(
        candles=candles,
        instrument=symbol,
        timeframe=interval,
        source="binance_spot_public",
        now=datetime.now(timezone.utc),
        max_age_seconds=max_age_seconds,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only technical snapshot from public Binance Spot candle data."
    )
    parser.add_argument("--symbol", default="BTCUSDT", help="e.g. BTCUSDT or ETHUSDT")
    parser.add_argument("--interval", default="1h", help="e.g. 5m, 15m, 1h, 4h, 1d")
    parser.add_argument("--limit", type=int, default=200, help="number of candles (1-1000)")
    parser.add_argument(
        "--max-age-seconds", type=float, default=7200,
        help="mark the latest candle stale when older than this threshold",
    )
    args = parser.parse_args(argv)
    if args.max_age_seconds < 0:
        parser.error("--max-age-seconds must be non-negative")
    try:
        report = analyze_symbol(args.symbol.upper(), args.interval, args.limit, args.max_age_seconds)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"analysis failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
