import unittest

from market_data.risk_plan import build_trade_plan


class TradePlanTests(unittest.TestCase):
    def test_long_plan_calculates_quantity_and_targets(self):
        plan = build_trade_plan(
            side="long", entry_price=100, stop_price=95,
            account_equity=10000, risk_fraction=0.01,
        )
        self.assertAlmostEqual(plan["risk_budget"], 100)
        self.assertAlmostEqual(plan["quantity"], 20)
        self.assertEqual([item["price"] for item in plan["targets"]], [105, 110, 115])
        self.assertAlmostEqual(plan["planned_price_risk"], 100)

    def test_short_targets_are_below_entry(self):
        plan = build_trade_plan(
            side="short", entry_price=100, stop_price=105,
            account_equity=10000, risk_fraction=0.01,
            reward_risks=(1, 2),
        )
        self.assertEqual([item["price"] for item in plan["targets"]], [95, 90])

    def test_notional_cap_reduces_quantity_and_risk(self):
        plan = build_trade_plan(
            side="long", entry_price=100, stop_price=90,
            account_equity=10000, risk_fraction=0.01, max_notional=500,
        )
        self.assertAlmostEqual(plan["quantity"], 5)
        self.assertAlmostEqual(plan["planned_price_risk"], 50)

    def test_rejects_risk_above_cap(self):
        with self.assertRaises(ValueError):
            build_trade_plan(
                side="long", entry_price=100, stop_price=95,
                account_equity=10000, risk_fraction=0.03,
                max_risk_fraction=0.02,
            )

    def test_rejects_wrong_side_stop(self):
        with self.assertRaises(ValueError):
            build_trade_plan(
                side="long", entry_price=100, stop_price=101,
                account_equity=10000,
            )

    def test_rejects_invalid_side_and_zero_stop_distance(self):
        with self.assertRaises(ValueError):
            build_trade_plan(
                side="buy", entry_price=100, stop_price=95,
                account_equity=10000,
            )


if __name__ == "__main__":
    unittest.main()
