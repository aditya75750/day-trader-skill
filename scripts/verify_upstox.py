from datetime import date,timedelta
import argparse,os,sys
from market_data.upstox import UpstoxAPIError,fetch_ohlc,fetch_historical_candles

def main():
    p=argparse.ArgumentParser(description="Verify read-only Upstox API access")
    p.add_argument("--instrument-key",required=True)
    a=p.parse_args()
    if not os.getenv("UPSTOX_ACCESS_TOKEN"):
        print("FAIL: UPSTOX_ACCESS_TOKEN missing; no request made."); return 2
    try:
        q=fetch_ohlc(a.instrument_key)
        candles=fetch_historical_candles(a.instrument_key,"days",1,date.today(),date.today()-timedelta(days=7))
        print("PASS: OHLC endpoint authenticated.")
        print(f"PASS: historical endpoint returned {len(candles)} candles.")
        print("Quote fields: "+", ".join(sorted(q["data"].keys())))
        print("No credentials printed. No orders submitted."); return 0
    except (UpstoxAPIError,ValueError,OSError) as e:
        print("FAIL:",e); return 1
if __name__=="__main__": sys.exit(main())
