import unittest

from market_data.trade_plan import build_trade_plan


class TradePlanTests(unittest.TestCase):
    def test_long_plan_places_stop_below_and_target_above_entry(self):
        plan = build_trade_plan(
            direction="long", entry_price=100, atr_value=2,
            account_equity=10_000, risk_fraction=0.01,
            stop_atr_multiple=1.5, reward_risk=2,
        )
        self.assertEqual(plan["stop_loss"], 97)
        self.assertEqual(plan["take_profit"], 106)
        self.assertAlmostEqual(plan["units"], 10_000 * 0.01 / 3)
        self.assertEqual(plan["execution"], "none")

    def test_short_plan_places_stop_above_and_target_below_entry(self):
        plan = build_trade_plan(
            direction="short", entry_price=100, atr_value=2,
            account_equity=10_000,
        )
        self.assertEqual(plan["stop_loss"], 103)
        self.assertEqual(plan["take_profit"], 94)

    def test_notional_cap_reduces_position_size_and_risk(self):
        plan = build_trade_plan(
            direction="long", entry_price=100, atr_value=2,
            account_equity=10_000, risk_fraction=0.01,
            max_notional=500,
        )
        self.assertEqual(plan["notional"], 500)
        self.assertTrue(plan["max_notional_applied"])
        self.assertLess(plan["estimated_price_risk"], plan["risk_budget_requested"])

    def test_rejects_risk_above_five_percent(self):
        with self.assertRaises(ValueError):
            build_trade_plan(
                direction="long", entry_price=100, atr_value=2,
                account_equity=10_000, risk_fraction=0.06,
            )

    def test_rejects_invalid_direction_and_nonpositive_levels(self):
        with self.assertRaises(ValueError):
            build_trade_plan(
                direction="buy", entry_price=100, atr_value=2,
                account_equity=10_000,
            )
        with self.assertRaises(ValueError):
            build_trade_plan(
                direction="long", entry_price=2, atr_value=2,
                account_equity=10_000,
            )


if __name__ == "__main__":
    unittest.main()
