"""In-memory paper broker for deterministic long-only simulations.

This module never connects to an exchange or broker and never places live orders.
All fills are simulated at caller-supplied prices. State is lost when the
process exits; this is intentionally not a production trading ledger.
"""
from __future__ import annotations

from math import isfinite
from typing import Any


def _positive(value: Any, field: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be numeric") from exc
    if not isfinite(number) or number <= 0:
        raise ValueError(f"{field} must be finite and positive")
    return number


class PaperBroker:
    """Minimal cash-account simulator with explicit simulated fill prices."""

    def __init__(self, initial_cash: float, fee_rate: float = 0.001) -> None:
        self.initial_cash = _positive(initial_cash, "initial_cash")
        self.cash = self.initial_cash
        self.fee_rate = float(fee_rate)
        if not isfinite(self.fee_rate) or not 0 <= self.fee_rate < 1:
            raise ValueError("fee_rate must be finite and in [0, 1)")
        self.quantity = 0.0
        self.average_entry = 0.0
        self.realized_pnl = 0.0
        self.fees_paid = 0.0
        self.ledger: list[dict[str, Any]] = []

    def buy(self, quantity: float, fill_price: float, timestamp: str = "") -> dict[str, Any]:
        qty = _positive(quantity, "quantity")
        price = _positive(fill_price, "fill_price")
        if self.quantity > 0:
            raise ValueError("close the existing long position before buying again")
        fee = qty * price * self.fee_rate
        total = qty * price + fee
        if total > self.cash:
            raise ValueError("insufficient paper cash")
        self.cash -= total
        self.quantity = qty
        self.average_entry = price
        self.fees_paid += fee
        trade = {"side": "buy", "quantity": qty, "fill_price": price,
                 "fee": fee, "timestamp": timestamp}
        self.ledger.append(trade)
        return dict(trade)

    def sell(self, quantity: float, fill_price: float, timestamp: str = "") -> dict[str, Any]:
        qty = _positive(quantity, "quantity")
        price = _positive(fill_price, "fill_price")
        if self.quantity <= 0 or qty > self.quantity:
            raise ValueError("sell quantity exceeds the open paper position")
        fee = qty * price * self.fee_rate
        proceeds = qty * price - fee
        gross = (price - self.average_entry) * qty
        entry_fee_share = (self.fees_paid - sum(x["fee"] for x in self.ledger if x["side"] == "sell"))
        # Entry fee is allocated proportionally for a partial close.
        total_entry_fee = next(x["fee"] for x in self.ledger if x["side"] == "buy")
        allocated_entry_fee = total_entry_fee * (qty / self.quantity)
        net = gross - allocated_entry_fee - fee
        self.cash += proceeds
        self.quantity -= qty
        self.realized_pnl += net
        self.fees_paid += fee
        if self.quantity == 0:
            self.average_entry = 0.0
        trade = {"side": "sell", "quantity": qty, "fill_price": price,
                 "fee": fee, "gross_pnl": gross, "net_pnl": net,
                 "timestamp": timestamp}
        self.ledger.append(trade)
        return dict(trade)

    def snapshot(self, mark_price: float | None = None) -> dict[str, Any]:
        mark = None if mark_price is None else _positive(mark_price, "mark_price")
        unrealized = (
            (mark - self.average_entry) * self.quantity
            if mark is not None and self.quantity > 0 else 0.0
        )
        equity = self.cash + (mark * self.quantity if mark is not None else 0.0)
        return {
            "cash": self.cash,
            "position_quantity": self.quantity,
            "average_entry": self.average_entry,
            "mark_price": mark,
            "unrealized_gross_pnl": unrealized,
            "realized_net_pnl": self.realized_pnl,
            "fees_paid": self.fees_paid,
            "equity_at_mark": equity if mark is not None else None,
            "ledger": [dict(item) for item in self.ledger],
            "mode": "paper_only_no_live_connection",
        }
