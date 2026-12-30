"""Explicit-input trade planning and risk sizing for research/paper trading.

No market signal is generated and no order is submitted. Prices, equity,
risk fraction, and direction must be supplied by the caller.
"""
from __future__ import annotations

from math import isfinite
from typing import Any, Sequence


def _positive(value: Any, field: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be numeric") from exc
    if not isfinite(number) or number <= 0:
        raise ValueError(f"{field} must be finite and positive")
    return number


def build_trade_plan(
    *,
    side: str,
    entry_price: float,
    stop_price: float,
    account_equity: float,
    risk_fraction: float = 0.01,
    reward_risks: Sequence[float] = (1.0, 2.0, 3.0),
    max_risk_fraction: float = 0.02,
    max_notional: float | None = None,
) -> dict[str, Any]:
    """Calculate theoretical quantity, stop risk, and target prices.

    risk_fraction and max_risk_fraction are decimal fractions (0.01 = 1%).
    Quantity is not rounded to exchange lot/tick rules. Fees, slippage, gaps,
    funding, taxes, and liquidity are excluded and must be modelled separately.
    """
    direction = str(side).lower()
    if direction not in {"long", "short"}:
        raise ValueError("side must be 'long' or 'short'")

    entry = _positive(entry_price, "entry_price")
    stop = _positive(stop_price, "stop_price")
    equity = _positive(account_equity, "account_equity")
    risk = _positive(risk_fraction, "risk_fraction")
    risk_cap = _positive(max_risk_fraction, "max_risk_fraction")

    if risk > 1 or risk_cap > 1:
        raise ValueError("risk fractions must not exceed 1 (100%)")
    if risk > risk_cap:
        raise ValueError("risk_fraction exceeds max_risk_fraction")
    if direction == "long" and stop >= entry:
        raise ValueError("long stop_price must be below entry_price")
    if direction == "short" and stop <= entry:
        raise ValueError("short stop_price must be above entry_price")

    multiples = [_positive(value, "reward_risks") for value in reward_risks]
    if not multiples:
        raise ValueError("at least one reward/risk multiple is required")

    per_unit_risk = abs(entry - stop)
    risk_budget = equity * risk
    quantity = risk_budget / per_unit_risk
    if max_notional is not None:
        cap = _positive(max_notional, "max_notional")
        quantity = min(quantity, cap / entry)

    notional = quantity * entry
    planned_price_risk = quantity * per_unit_risk
    targets = []
    for multiple in multiples:
        target = entry + per_unit_risk * multiple if direction == "long" else entry - per_unit_risk * multiple
        targets.append({
            "risk_reward": multiple,
            "price": target,
            "potential_gross_profit": per_unit_risk * multiple * quantity,
        })

    return {
        "side": direction,
        "entry_price": entry,
        "stop_price": stop,
        "targets": targets,
        "account_equity": equity,
        "risk_fraction": risk,
        "risk_budget": risk_budget,
        "quantity": quantity,
        "position_notional": notional,
        "planned_price_risk": planned_price_risk,
        "actual_risk_fraction": planned_price_risk / equity,
        "exposure_fraction": notional / equity,
        "costs_included": False,
        "disclaimer": "Theoretical research calculation only; not a trade instruction or order.",
    }
