"""CLI for hypothetical ATR-based trade-plan calculations."""
from __future__ import annotations

import argparse
import json
import sys

from market_data.trade_plan import build_trade_plan


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Calculate a research-only hypothetical entry/stop/target plan."
    )
    parser.add_argument("--direction", choices=("long", "short"), required=True)
    parser.add_argument("--entry", type=float, required=True, help="hypothetical reference entry")
    parser.add_argument("--atr", type=float, required=True, help="ATR value for the chosen timeframe")
    parser.add_argument("--equity", type=float, required=True, help="paper account equity")
    parser.add_argument("--risk", type=float, default=0.01, help="risk fraction, e.g. 0.01 for 1%")
    parser.add_argument("--stop-atr", type=float, default=1.5)
    parser.add_argument("--rr", type=float, default=2.0, help="reward-to-risk multiple")
    parser.add_argument("--max-notional", type=float, default=None)
    args = parser.parse_args(argv)
    try:
        result = build_trade_plan(
            direction=args.direction,
            entry_price=args.entry,
            atr_value=args.atr,
            account_equity=args.equity,
            risk_fraction=args.risk,
            stop_atr_multiple=args.stop_atr,
            reward_risk=args.rr,
            max_notional=args.max_notional,
        )
    except ValueError as exc:
        print(f"trade plan rejected: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
