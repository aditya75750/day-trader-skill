import unittest
from unittest.mock import patch

from market_data import analyze


def sample_candles(count=60):
    rows = []
    for i in range(count):
        close = 100 + i
        rows.append({
            "open_time": f"2026-12-30T10:{i:02d}:00+00:00",
            "open": close - 0.5,
            "high": close + 1,
            "low": close - 1,
            "close": close,
            "volume": 10,
        })
    return rows


class AnalyzeCliTests(unittest.TestCase):
    @patch("market_data.analyze.fetch_klines", return_value=sample_candles())
    def test_analyze_symbol_returns_descriptive_report(self, fetch):
        report = analyze.analyze_symbol("BTCUSDT", "1h", 60, 7200)
        fetch.assert_called_once_with(symbol="BTCUSDT", interval="1h", limit=60)
        self.assertEqual(report["instrument"], "BTCUSDT")
        self.assertEqual(report["source"], "binance_spot_public")
        self.assertIn("latest", report)

    @patch("market_data.analyze.fetch_klines", side_effect=OSError("network unavailable"))
    def test_cli_returns_nonzero_on_provider_error(self, fetch):
        self.assertEqual(analyze.main(["--symbol", "BTCUSDT"]), 1)


if __name__ == "__main__":
    unittest.main()
