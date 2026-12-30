import unittest

from market_data.indicators import ema, macd, rsi, vwap


class IndicatorTests(unittest.TestCase):
    def test_ema_sma_seed_and_alignment(self):
        result = ema([1, 2, 3, 4, 5], 3)
        self.assertEqual(result[:2], [None, None])
        self.assertAlmostEqual(result[2], 2.0)
        self.assertAlmostEqual(result[3], 3.0)

    def test_rsi_rising_series(self):
        result = rsi([1, 2, 3, 4, 5], 3)
        self.assertEqual(result[:3], [None, None, None])
        self.assertAlmostEqual(result[3], 100.0)

    def test_rsi_falling_series(self):
        self.assertAlmostEqual(rsi([5, 4, 3, 2, 1], 3)[3], 0.0)

    def test_macd_alignment_and_histogram(self):
        result = macd(list(range(1, 50)), 3, 6, 2)
        self.assertIsNone(result["macd"][4])
        self.assertIsNotNone(result["signal"][6])
        self.assertAlmostEqual(
            result["histogram"][6],
            result["macd"][6] - result["signal"][6],
        )

    def test_vwap_resets_by_session(self):
        result = vwap(
            [11, 12, 21], [9, 10, 19], [10, 11, 20], [2, 2, 4],
            ["day1", "day1", "day2"],
        )
        self.assertAlmostEqual(result[0], 10.0)
        self.assertAlmostEqual(result[1], 10.5)
        self.assertAlmostEqual(result[2], 20.0)

    def test_vwap_rejects_mismatched_arrays(self):
        with self.assertRaises(ValueError):
            vwap([1], [1, 2], [1], [1])


if __name__ == "__main__":
    unittest.main()
