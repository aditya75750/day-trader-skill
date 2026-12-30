import unittest
from datetime import date
from unittest.mock import patch
from market_data.upstox import UpstoxAPIError,_token,fetch_historical_candles,fetch_ohlc

class AdapterTests(unittest.TestCase):
    def test_missing_token(self):
        with patch.dict("os.environ",{},clear=True):
            with self.assertRaises(ValueError): _token()
    @patch("market_data.upstox._get")
    def test_historical_candles_normalized(self,get):
        get.return_value={"status":"success","data":{"candles":[["2026-12-29T09:15:00+05:30",100,105,99,104,1200,0]]}}
        rows=fetch_historical_candles("NSE_EQ|INE848E01016","minutes",5,date(2026,12,29),date(2026,12,28),token="test")
        self.assertEqual(rows[0]["close"],104.0)
        self.assertEqual(rows[0]["source"],"upstox_api_v3")
    def test_invalid_instrument(self):
        with self.assertRaises(ValueError): fetch_historical_candles("RELIANCE","minutes",1,date(2026,12,29),token="test")
    def test_invalid_interval(self):
        with self.assertRaises(ValueError): fetch_historical_candles("NSE_EQ|ABC","minutes",301,date(2026,12,29),token="test")
    @patch("market_data.upstox._get")
    def test_ohlc_quote(self,get):
        get.return_value={"status":"success","data":{"NSE_EQ:ABC":{"last_price":123.4}}}
        self.assertEqual(fetch_ohlc("NSE_EQ|ABC",token="test")["data"]["last_price"],123.4)
    @patch("market_data.upstox._get")
    def test_empty_quote(self,get):
        get.return_value={"status":"success","data":{}}
        with self.assertRaises(UpstoxAPIError): fetch_ohlc("NSE_EQ|ABC",token="test")
if __name__=="__main__": unittest.main()
