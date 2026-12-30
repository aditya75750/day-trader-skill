"""Research-only entry, stop, target, and position-sizing calculations.

This module creates a hypothetical trade plan from explicit user inputs.
It never places orders and does not predict whether a trade will succeed.
"""
from __future__ import annotations

from math import isfinite
from typing import Any


def _positive(value: Any, name: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be numeric") from exc
    if not isfinite(number) or number <= 0:
        raise ValueError(f"{name} must be finite and positive")
    return number


def build_trade_plan(
    *,
    direction: str,
    entry_price: float,
    atr_value: float,
    account_equity: float,
    risk_fraction: float = 0.01,
    stop_atr_multiple: float = 1.5,
    reward_risk: float = 2.0,
    max_notional: float | None = None,
) -> dict[str, Any]:
    """Build a hypothetical ATR-based plan for a long or short setup.

    The entry is an assumed reference price, not an execution price. The stop
    distance is ATR * stop_atr_multiple and the target is reward_risk times
    that distance. Position size is based on the price distance only; fees,
    slippage, funding, lot sizes, and market impact are not included.
    """
    side = direction.strip().lower() if isinstance(direction, str) else ""
    if side not in {"long", "short"}:
        raise ValueError("direction must be 'long' or 'short'")

    entry = _positive(entry_price, "entry_price")
    atr = _positive(atr_value, "atr_value")
    equity = _positive(account_equity, "account_equity")
    fraction = _positive(risk_fraction, "risk_fraction")
    multiple = _positive(stop_atr_multiple, "stop_atr_multiple")
    rr = _positive(reward_risk, "reward_risk")

    # Conservative guardrail: this research helper will not size above 5% risk.
    if fraction > 0.05:
        raise ValueError("risk_fraction must not exceed 0.05 (5%)")

    stop_distance = atr * multiple
    target_distance = stop_distance * rr
    if side == "long":
        stop = entry - stop_distance
        target = entry + target_distance
    else:
        stop = entry + stop_distance
        target = entry - target_distance

    if stop <= 0 or target <= 0:
        raise ValueError("calculated stop and target must be positive")

    risk_budget = equity * fraction
    units = risk_budget / stop_distance
    notional = units * entry
    capped = False
    if max_notional is not None:
        cap = _positive(max_notional, "max_notional")
        if notional > cap:
            units = cap / entry
            notional = cap
            capped = True

    estimated_price_risk = units * stop_distance
    return {
        "status": "research_only",
        "execution": "none",
        "direction": side,
        "reference_entry": entry,
        "stop_loss": stop,
        "take_profit": target,
        "stop_distance": stop_distance,
        "reward_risk": rr,
        "account_equity": equity,
        "risk_fraction_requested": fraction,
        "risk_budget_requested": risk_budget,
        "estimated_price_risk": estimated_price_risk,
        "estimated_risk_fraction": estimated_price_risk / equity,
        "units": units,
        "notional": notional,
        "max_notional_applied": capped,
        "limitations": [
            "reference entry is hypothetical; no execution is attempted",
            "position sizing excludes fees, slippage, funding, and market impact",
            "instrument lot sizes, tick sizes, and exchange rules are not applied",
            "ATR-based levels are research parameters, not guaranteed outcomes",
        ],
    }
