"""Provider-neutral market analysis and risk calculations.

This module produces descriptive research metrics only. It does not create
trade orders, guarantee outcomes, or connect to brokerage accounts.
"""
from __future__ import annotations

from datetime import datetime, timezone
from math import isfinite
from typing import Any, Sequence

from market_data.indicators import ema, macd, rsi


def _finite_number(value: Any, field: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be numeric") from exc
    if not isfinite(number):
        raise ValueError(f"{field} must be finite")
    return number


def validate_candles(candles: Sequence[dict[str, Any]]) -> list[str]:
    """Validate normalized OHLCV candles; return non-fatal quality warnings."""
    if not candles:
        raise ValueError("at least one candle is required")
    warnings: list[str] = []
    previous_time: datetime | None = None
    for index, candle in enumerate(candles):
        if not isinstance(candle, dict):
            raise ValueError(f"candle {index} must be an object")
        values = {
            key: _finite_number(candle.get(key), f"candle {index} {key}")
            for key in ("open", "high", "low", "close", "volume")
        }
        if values["volume"] < 0:
            raise ValueError(f"candle {index} volume must be non-negative")
        if values["high"] < max(values["open"], values["close"], values["low"]):
            raise ValueError(f"candle {index} high is inconsistent with OHLC")
        if values["low"] > min(values["open"], values["close"], values["high"]):
            raise ValueError(f"candle {index} low is inconsistent with OHLC")
        raw_time = candle.get("open_time")
        if not isinstance(raw_time, str):
            raise ValueError(f"candle {index} open_time must be an ISO timestamp")
        try:
            stamp = datetime.fromisoformat(raw_time.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError(f"candle {index} open_time is invalid") from exc
        if stamp.tzinfo is None or stamp.utcoffset() is None:
            raise ValueError(f"candle {index} open_time must include a timezone")
        if previous_time is not None:
            if stamp < previous_time:
                raise ValueError("candles must be chronological")
            if stamp == previous_time:
                warnings.append("duplicate candle timestamp detected")
        previous_time = stamp
    return warnings


def atr(
    highs: Sequence[float], lows: Sequence[float], closes: Sequence[float],
    period: int = 14,
) -> list[float | None]:
    """Wilder Average True Range, aligned to input candles."""
    if not (len(highs) == len(lows) == len(closes)):
        raise ValueError("highs, lows, and closes must have equal lengths")
    if isinstance(period, bool) or period < 1:
        raise ValueError("period must be >= 1")
    high = [_finite_number(v, "highs") for v in highs]
    low = [_finite_number(v, "lows") for v in lows]
    close = [_finite_number(v, "closes") for v in closes]
    true_ranges: list[float] = []
    for i, (h, l) in enumerate(zip(high, low)):
        if h < l:
            raise ValueError("each high must be >= low")
        previous_close = close[i - 1] if i else close[i]
        true_ranges.append(max(h - l, abs(h - previous_close), abs(l - previous_close)))
    output: list[float | None] = [None] * len(high)
    if len(true_ranges) < period:
        return output
    current = sum(true_ranges[:period]) / period
    output[period - 1] = current
    for i in range(period, len(true_ranges)):
        current = ((period - 1) * current + true_ranges[i]) / period
        output[i] = current
    return output


def calculate_position_size(
    account_equity: float,
    risk_fraction: float,
    entry_price: float,
    stop_price: float,
    max_notional: float | None = None,
) -> dict[str, float]:
    """Return a theoretical size from explicit inputs; excludes fees and slippage."""
    equity = _finite_number(account_equity, "account_equity")
    fraction = _finite_number(risk_fraction, "risk_fraction")
    entry = _finite_number(entry_price, "entry_price")
    stop = _finite_number(stop_price, "stop_price")
    if equity <= 0 or not 0 < fraction <= 1 or entry <= 0:
        raise ValueError("equity and entry must be positive; risk_fraction must be in (0, 1]")
    distance = abs(entry - stop)
    if distance <= 0:
        raise ValueError("entry_price and stop_price must differ")
    risk_budget = equity * fraction
    units = risk_budget / distance
    notional = units * entry
    if max_notional is not None:
        cap = _finite_number(max_notional, "max_notional")
        if cap <= 0:
            raise ValueError("max_notional must be positive")
        units = min(units, cap / entry)
        notional = units * entry
    return {
        "units": units,
        "risk_budget": risk_budget,
        "estimated_price_risk": units * distance,
        "notional": notional,
    }


def build_analysis(
    candles: Sequence[dict[str, Any]],
    instrument: str,
    timeframe: str,
    source: str,
    now: datetime | None = None,
    max_age_seconds: float = 300.0,
) -> dict[str, Any]:
    """Build a timestamped descriptive snapshot, with explicit quality warnings."""
    warnings = validate_candles(candles)
    if not all(isinstance(v, str) and v.strip() for v in (instrument, timeframe, source)):
        raise ValueError("instrument, timeframe, and source are required")
    if max_age_seconds < 0:
        raise ValueError("max_age_seconds must be non-negative")
    current_time = now or datetime.now(timezone.utc)
    if current_time.tzinfo is None or current_time.utcoffset() is None:
        raise ValueError("now must be timezone-aware")
    last_time = datetime.fromisoformat(candles[-1]["open_time"].replace("Z", "+00:00"))
    age = max(0.0, (current_time - last_time).total_seconds())
    if age > max_age_seconds:
        warnings.append("latest candle is stale for the configured age threshold")

    closes = [_finite_number(c["close"], "close") for c in candles]
    highs = [_finite_number(c["high"], "high") for c in candles]
    lows = [_finite_number(c["low"], "low") for c in candles]
    volumes = [_finite_number(c["volume"], "volume") for c in candles]
    ema20 = ema(closes, 20)
    ema50 = ema(closes, 50)
    rsi14 = rsi(closes, 14)
    macd_values = macd(closes)
    atr14 = atr(highs, lows, closes, 14)
    trend = "insufficient_data"
    if ema20[-1] is not None and ema50[-1] is not None:
        trend = "uptrend" if ema20[-1] > ema50[-1] else "downtrend" if ema20[-1] < ema50[-1] else "neutral"
    return {
        "instrument": instrument,
        "timeframe": timeframe,
        "source": source,
        "last_candle_time": last_time.isoformat(),
        "data_age_seconds": age,
        "data_quality": "warning" if warnings else "ok",
        "warnings": warnings,
        "trend_observation": trend,
        "latest": {
            "close": closes[-1],
            "volume": volumes[-1],
            "ema20": ema20[-1],
            "ema50": ema50[-1],
            "rsi14": rsi14[-1],
            "macd": macd_values["macd"][-1],
            "macd_signal": macd_values["signal"][-1],
            "macd_histogram": macd_values["histogram"][-1],
            "atr14": atr14[-1],
        },
        "disclaimer": "Descriptive research metrics only; not a trade instruction or prediction.",
    }
