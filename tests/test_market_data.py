import unittest
from market_data.crypto_binance import normalize_klines, validate_request


class CryptoDataTests(unittest.TestCase):
    def test_valid_request(self):
        validate_request("BTCUSDT", "1h", 100)

    def test_invalid_symbol(self):
        with self.assertRaises(ValueError):
            validate_request("BTC/USDT", "1h", 100)

    def test_invalid_interval(self):
        with self.assertRaises(ValueError):
            validate_request("BTCUSDT", "2m", 100)

    def test_invalid_limit(self):
        with self.assertRaises(ValueError):
            validate_request("BTCUSDT", "1h", 1001)

    def test_normalize_kline(self):
        row = [0, "10", "12", "9", "11", "5", 60000]
        candle = normalize_klines([row])[0]
        self.assertEqual(candle["open"], 10.0)
        self.assertEqual(candle["close"], 11.0)
        self.assertEqual(candle["volume"], 5.0)
        self.assertEqual(candle["source"], "binance_spot_public")


if __name__ == "__main__":
    unittest.main()
