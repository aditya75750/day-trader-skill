"""Leakage-aware, long-only candle backtesting for research.

Signals are assumed to be known only after each candle closes. A signal at
index i is therefore executed at the next candle's open (i + 1). This first
version has no leverage, shorting, partial fills, or live-order capability.
"""
from __future__ import annotations

from math import isfinite
from typing import Any, Sequence

from market_data.analysis import validate_candles


def run_backtest(
    candles: Sequence[dict[str, Any]],
    signals: Sequence[int],
    *,
    initial_cash: float = 10_000.0,
    quantity: float = 1.0,
    fee_rate: float = 0.001,
    slippage_rate: float = 0.0005,
) -> dict[str, Any]:
    """Backtest long/flat signals with next-open fills and explicit costs.

    signals must align with candles and contain only 0 (flat) or 1 (long).
    Signal at the final candle is ignored because no next open is available.
    Any open position is liquidated at the final close for reporting.
    """
    validate_candles(candles)
    if len(signals) != len(candles):
        raise ValueError("signals must have the same length as candles")
    if any(isinstance(s, bool) or s not in (0, 1) for s in signals):
        raise ValueError("signals must contain only 0 (flat) or 1 (long)")

    def positive_finite(value: float, name: str) -> float:
        number = float(value)
        if not isfinite(number) or number <= 0:
            raise ValueError(f"{name} must be finite and positive")
        return number

    cash = positive_finite(initial_cash, "initial_cash")
    qty = positive_finite(quantity, "quantity")
    fee = float(fee_rate)
    slip = float(slippage_rate)
    if not isfinite(fee) or not 0 <= fee < 1:
        raise ValueError("fee_rate must be finite and in [0, 1)")
    if not isfinite(slip) or not 0 <= slip < 1:
        raise ValueError("slippage_rate must be finite and in [0, 1)")

    position = False
    entry_fill = 0.0
    entry_fee = 0.0
    entry_time = ""
    trades: list[dict[str, Any]] = []
    equity_curve: list[float] = []
    peak = cash
    max_drawdown = 0.0

    for index, candle in enumerate(candles):
        # Apply the previous candle's completed signal at this candle's open.
        desired = signals[index - 1] if index > 0 else 0
        open_price = float(candle["open"])

        if desired == 1 and not position:
            entry_fill = open_price * (1 + slip)
            entry_fee = entry_fill * qty * fee
            required_cash = entry_fill * qty + entry_fee
            if required_cash > cash:
                raise ValueError("insufficient cash for the requested fixed quantity")
            cash -= required_cash
            entry_time = candle["open_time"]
            position = True
        elif desired == 0 and position:
            exit_fill = open_price * (1 - slip)
            exit_fee = exit_fill * qty * fee
            cash += exit_fill * qty - exit_fee
            gross = (exit_fill - entry_fill) * qty
            net = gross - entry_fee - exit_fee
            trades.append({
                "entry_time": entry_time,
                "exit_time": candle["open_time"],
                "entry_price": entry_fill,
                "exit_price": exit_fill,
                "quantity": qty,
                "gross_pnl": gross,
                "fees": entry_fee + exit_fee,
                "net_pnl": net,
            })
            position = False
            entry_fill = entry_fee = 0.0
            entry_time = ""

        close_price = float(candle["close"])
        equity = cash + (qty * close_price if position else 0.0)
        equity_curve.append(equity)
        peak = max(peak, equity)
        if peak > 0:
            max_drawdown = max(max_drawdown, (peak - equity) / peak)

    # Force-close at the final close so results never include an open position.
    if position:
        last = candles[-1]
        exit_fill = float(last["close"]) * (1 - slip)
        exit_fee = exit_fill * qty * fee
        cash += exit_fill * qty - exit_fee
        gross = (exit_fill - entry_fill) * qty
        net = gross - entry_fee - exit_fee
        trades.append({
            "entry_time": entry_time,
            "exit_time": last.get("close_time") or last["open_time"],
            "entry_price": entry_fill,
            "exit_price": exit_fill,
            "quantity": qty,
            "gross_pnl": gross,
            "fees": entry_fee + exit_fee,
            "net_pnl": net,
        })
        equity_curve[-1] = cash
        peak = max(peak, cash)
        if peak > 0:
            max_drawdown = max(max_drawdown, (peak - cash) / peak)

    wins = sum(1 for trade in trades if trade["net_pnl"] > 0)
    gross_profit = sum(trade["net_pnl"] for trade in trades if trade["net_pnl"] > 0)
    gross_loss = -sum(trade["net_pnl"] for trade in trades if trade["net_pnl"] < 0)
    return {
        "initial_cash": float(initial_cash),
        "final_equity": cash,
        "net_pnl": cash - float(initial_cash),
        "total_return": (cash / float(initial_cash)) - 1,
        "max_drawdown": max_drawdown,
        "trade_count": len(trades),
        "win_rate": wins / len(trades) if trades else 0.0,
        "profit_factor": gross_profit / gross_loss if gross_loss else None,
        "trades": trades,
        "equity_curve": equity_curve,
        "execution_model": "signal_at_close_next_candle_open",
        "costs": {"fee_rate_per_side": fee, "slippage_rate_per_side": slip},
        "limitations": [
            "long-only; no leverage, shorting, partial fills, or market impact",
            "fixed quantity; no compounding or portfolio-level allocation",
            "final open position is liquidated at the final close",
            "results are historical simulation, not a prediction",
        ],
    }
