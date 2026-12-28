"""Pure-Python technical indicators for OHLCV candle data.

Functions return aligned lists. Values before an indicator is ready are None.
VWAP resets whenever the caller-supplied session key changes.
"""
from __future__ import annotations

from math import isfinite
from typing import Any, Sequence


def _numbers(values: Sequence[float], name: str) -> list[float]:
    result = [float(value) for value in values]
    if any(not isfinite(value) for value in result):
        raise ValueError(f"{name} must contain only finite numbers")
    return result


def ema(values: Sequence[float], period: int) -> list[float | None]:
    """EMA seeded with the first-period simple moving average."""
    data = _numbers(values, "values")
    if isinstance(period, bool) or period < 1:
        raise ValueError("period must be >= 1")
    output: list[float | None] = [None] * len(data)
    if len(data) < period:
        return output
    alpha = 2.0 / (period + 1.0)
    current = sum(data[:period]) / period
    output[period - 1] = current
    for index in range(period, len(data)):
        current = alpha * data[index] + (1.0 - alpha) * current
        output[index] = current
    return output


def rsi(closes: Sequence[float], period: int = 14) -> list[float | None]:
    """Wilder RSI; first value appears after period price changes."""
    data = _numbers(closes, "closes")
    if isinstance(period, bool) or period < 1:
        raise ValueError("period must be >= 1")
    output: list[float | None] = [None] * len(data)
    if len(data) <= period:
        return output
    changes = [data[i] - data[i - 1] for i in range(1, len(data))]
    gains = [max(change, 0.0) for change in changes]
    losses = [max(-change, 0.0) for change in changes]
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period

    def score(gain: float, loss: float) -> float:
        if loss == 0:
            return 100.0 if gain > 0 else 50.0
        if gain == 0:
            return 0.0
        return 100.0 - (100.0 / (1.0 + gain / loss))

    output[period] = score(avg_gain, avg_loss)
    for index in range(period + 1, len(data)):
        change_index = index - 1
        avg_gain = ((period - 1) * avg_gain + gains[change_index]) / period
        avg_loss = ((period - 1) * avg_loss + losses[change_index]) / period
        output[index] = score(avg_gain, avg_loss)
    return output


def macd(
    closes: Sequence[float], fast_period: int = 12, slow_period: int = 26,
    signal_period: int = 9,
) -> dict[str, list[float | None]]:
    """Return aligned MACD, signal, and histogram series."""
    if fast_period >= slow_period:
        raise ValueError("fast_period must be less than slow_period")
    data = _numbers(closes, "closes")
    fast = ema(data, fast_period)
    slow = ema(data, slow_period)
    line: list[float | None] = [
        (fast[i] - slow[i]) if fast[i] is not None and slow[i] is not None else None
        for i in range(len(data))
    ]
    valid_line = [value for value in line if value is not None]
    valid_signal = ema(valid_line, signal_period)
    signal: list[float | None] = [None] * len(data)
    cursor = 0
    for i, value in enumerate(line):
        if value is not None:
            signal[i] = valid_signal[cursor]
            cursor += 1
    histogram = [
        (line[i] - signal[i]) if line[i] is not None and signal[i] is not None else None
        for i in range(len(data))
    ]
    return {"macd": line, "signal": signal, "histogram": histogram}


def vwap(
    highs: Sequence[float], lows: Sequence[float], closes: Sequence[float],
    volumes: Sequence[float], sessions: Sequence[Any] | None = None,
) -> list[float | None]:
    """Session VWAP using typical price; resets on session-key changes.

    For crypto, callers can use UTC date/session keys. For NSE/BSE, callers
    should pass Asia/Kolkata trading-session dates. Data must be chronological.
    """
    high = _numbers(highs, "highs")
    low = _numbers(lows, "lows")
    close = _numbers(closes, "closes")
    volume = _numbers(volumes, "volumes")
    lengths = {len(high), len(low), len(close), len(volume)}
    if len(lengths) != 1:
        raise ValueError("OHLCV arrays must have equal lengths")
    if any(v < 0 for v in volume):
        raise ValueError("volumes must be non-negative")
    if sessions is not None and len(sessions) != len(close):
        raise ValueError("sessions must match OHLCV length")
    keys = list(sessions) if sessions is not None else [0] * len(close)
    output: list[float | None] = []
    running_pv = 0.0
    running_volume = 0.0
    previous_key: Any = object()
    for h, l, c, vol, key in zip(high, low, close, volume, keys):
        if key != previous_key:
            running_pv = 0.0
            running_volume = 0.0
            previous_key = key
        typical_price = (h + l + c) / 3.0
        running_pv += typical_price * vol
        running_volume += vol
        output.append(running_pv / running_volume if running_volume else None)
    return output
