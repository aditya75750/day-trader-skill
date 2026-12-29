import unittest
from datetime import datetime, timezone, timedelta

from market_data.analysis import atr, build_analysis, calculate_position_size, validate_candles


def candles(count=60):
    start = datetime(2026, 12, 29, 10, 0, tzinfo=timezone.utc)
    rows = []
    for i in range(count):
        close = 100 + i
        rows.append({
            "open_time": (start + timedelta(minutes=i)).isoformat(),
            "open": close - 0.5,
            "high": close + 1,
            "low": close - 1,
            "close": close,
            "volume": 10,
            "source": "fixture",
        })
    return rows


class AnalysisTests(unittest.TestCase):
    def test_atr_wilder_alignment(self):
        values = atr([11, 12, 13], [9, 10, 11], [10, 11, 12], 2)
        self.assertIsNone(values[0])
        self.assertAlmostEqual(values[1], 2.0)
        self.assertAlmostEqual(values[2], 2.0)

    def test_atr_rejects_mismatched_inputs(self):
        with self.assertRaises(ValueError):
            atr([2], [1, 1], [1])

    def test_candle_validation_rejects_bad_ohlc(self):
        row = candles(1)
        row[0]["high"] = 90
        with self.assertRaises(ValueError):
            validate_candles(row)

    def test_candle_validation_rejects_naive_timestamp(self):
        row = candles(1)
        row[0]["open_time"] = "2026-12-29T10:00:00"
        with self.assertRaises(ValueError):
            validate_candles(row)

    def test_build_analysis_marks_stale_data(self):
        rows = candles()
        now = datetime(2026, 12, 30, tzinfo=timezone.utc)
        report = build_analysis(rows, "BTCUSDT", "1m", "fixture", now, 60)
        self.assertEqual(report["data_quality"], "warning")
        self.assertIn("stale", report["warnings"][0])
        self.assertEqual(report["trend_observation"], "uptrend")
        self.assertIsNotNone(report["latest"]["atr14"])

    def test_position_size_respects_notional_cap(self):
        result = calculate_position_size(10000, 0.01, 100, 95, max_notional=500)
        self.assertAlmostEqual(result["units"], 5)
        self.assertAlmostEqual(result["estimated_price_risk"], 25)
        self.assertAlmostEqual(result["notional"], 500)

    def test_position_size_rejects_zero_stop_distance(self):
        with self.assertRaises(ValueError):
            calculate_position_size(10000, 0.01, 100, 100)


if __name__ == "__main__":
    unittest.main()
