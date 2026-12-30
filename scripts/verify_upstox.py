"""Verify authenticated, read-only Upstox quote and historical candle access."""
from datetime import date,timedelta
import argparse,os,sys
from market_data.upstox import UpstoxAPIError,fetch_ohlc,fetch_historical_candles

def main():
    parser=argparse.ArgumentParser(description="Verify read-only Upstox API access")
    parser.add_argument("--instrument-key",required=True)
    args=parser.parse_args()
    if not os.getenv("UPSTOX_ACCESS_TOKEN"):
        print("FAIL: UPSTOX_ACCESS_TOKEN missing; no network request made."); return 2
    try:
        quote=fetch_ohlc(args.instrument_key,"1d")
        candles=fetch_historical_candles(args.instrument_key,"days",1,date.today(),date.today()-timedelta(days=7))
        print("PASS: OHLC endpoint authenticated.")
        print(f"PASS: historical endpoint returned {len(candles)} candles.")
        print("Quote fields: "+", ".join(sorted(quote["data"].keys())))
        print("No credentials printed. No orders submitted."); return 0
    except (UpstoxAPIError,ValueError,OSError) as exc:
        print(f"FAIL: {exc}"); return 1
if __name__=="__main__": sys.exit(main())
