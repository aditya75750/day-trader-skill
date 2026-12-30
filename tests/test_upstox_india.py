import unittest
from datetime import date
from unittest.mock import patch
from market_data.upstox_india import UpstoxDataError, fetch_historical_candles, fetch_live_ohlc

class UpstoxAdapterTests(unittest.TestCase):
    def test_requires_token(self):
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(UpstoxDataError):
                fetch_live_ohlc("NSE_EQ|INE123A01016")
    def test_rejects_invalid_key(self):
        with self.assertRaises(ValueError):
            fetch_live_ohlc("RELIANCE")
    def test_rejects_invalid_interval(self):
        with self.assertRaises(ValueError):
            fetch_live_ohlc("NSE_EQ|INE123A01016", "5m")
    def test_rejects_invalid_history_interval(self):
        with self.assertRaises(ValueError):
            fetch_historical_candles("NSE_EQ|INE123A01016", interval=0)
    def test_history_normalization(self):
        payload={"status":"success","data":{"candles":[
            ["2026-12-29T09:20:00+05:30",101,103,100,102,500],
            ["2026-12-29T09:15:00+05:30",99,102,98,101,400]]}}
        with patch("market_data.upstox_india._get", return_value=payload):
            rows=fetch_historical_candles("NSE_EQ|INE123A01016","minutes",5,
                date(2026,12,29),date(2026,12,29),token="test-token")
        self.assertEqual([r["close"] for r in rows],[101,102])
    def test_live_quote_normalization(self):
        payload={"status":"success","data":{"NSE_EQ:RELIANCE":{"last_price":1234.5}}}
        with patch("market_data.upstox_india._get", return_value=payload):
            row=fetch_live_ohlc("NSE_EQ|INE002A01018",token="test-token")
        self.assertEqual(row["last_price"],1234.5)
        self.assertEqual(row["source"],"upstox_v3_live_ohlc")

if __name__ == "__main__":
    unittest.main()
