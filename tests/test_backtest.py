import unittest

from market_data.backtest import run_backtest


def sample_candles():
    return [
        {"open_time": "2026-12-01T00:00:00+00:00", "open": 100, "high": 101, "low": 99, "close": 100, "volume": 10},
        {"open_time": "2026-12-01T00:01:00+00:00", "open": 101, "high": 103, "low": 100, "close": 102, "volume": 10},
        {"open_time": "2026-12-01T00:02:00+00:00", "open": 102, "high": 104, "low": 101, "close": 103, "volume": 10},
        {"open_time": "2026-12-01T00:03:00+00:00", "open": 104, "high": 105, "low": 103, "close": 104, "volume": 10},
    ]


class BacktestTests(unittest.TestCase):
    def test_signal_executes_at_next_open_and_exits_next_open(self):
        result = run_backtest(
            sample_candles(), [0, 1, 0, 0],
            initial_cash=1000, quantity=1, fee_rate=0, slippage_rate=0,
        )
        self.assertEqual(result["trade_count"], 1)
        self.assertEqual(result["trades"][0]["entry_price"], 102)
        self.assertEqual(result["trades"][0]["exit_price"], 104)
        self.assertEqual(result["net_pnl"], 2)

    def test_fees_and_slippage_reduce_result(self):
        result = run_backtest(
            sample_candles(), [0, 1, 0, 0],
            initial_cash=1000, quantity=1, fee_rate=0.01, slippage_rate=0.01,
        )
        self.assertLess(result["net_pnl"], 2)
        self.assertGreater(result["trades"][0]["fees"], 0)

    def test_final_position_is_closed(self):
        result = run_backtest(
            sample_candles(), [0, 1, 1, 1],
            initial_cash=1000, quantity=1, fee_rate=0, slippage_rate=0,
        )
        self.assertEqual(result["trade_count"], 1)
        self.assertEqual(result["trades"][0]["exit_price"], 104)
        self.assertEqual(result["final_equity"], 1002)

    def test_rejects_invalid_signals(self):
        with self.assertRaises(ValueError):
            run_backtest(sample_candles(), [0, 1, 2, 0])

    def test_rejects_insufficient_cash(self):
        with self.assertRaises(ValueError):
            run_backtest(
                sample_candles(), [0, 1, 1, 1],
                initial_cash=10, quantity=1, fee_rate=0, slippage_rate=0,
            )


if __name__ == "__main__":
    unittest.main()
