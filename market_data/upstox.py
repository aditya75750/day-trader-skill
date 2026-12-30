"""Read-only Upstox API V3 market-data adapter. No trading endpoints."""
from __future__ import annotations
import os
from datetime import date
from typing import Any
from urllib.parse import quote
import requests

BASE_URL="https://api.upstox.com"
UNITS={"minutes":range(1,301),"hours":range(1,6),"days":(1,),"weeks":(1,),"months":(1,)}

class UpstoxAPIError(RuntimeError):
    """Sanitized provider/API error."""

def _token(token: str|None=None)->str:
    value=token or os.getenv("UPSTOX_ACCESS_TOKEN","")
    if not value.strip():
        raise ValueError("Set UPSTOX_ACCESS_TOKEN locally; do not paste it into chat or GitHub.")
    return value.strip()

def _get(path: str,params: dict[str,Any],token: str|None=None,timeout: float=15)->dict[str,Any]:
    try:
        response=requests.get(BASE_URL+path,params=params,
            headers={"Accept":"application/json","Authorization":"Bearer "+_token(token)},timeout=timeout)
        response.raise_for_status()
        payload=response.json()
    except requests.RequestException as exc:
        status=getattr(getattr(exc,"response",None),"status_code",None)
        raise UpstoxAPIError(f"Upstox request failed (HTTP {status or 'network error'}).") from None
    except ValueError:
        raise UpstoxAPIError("Upstox returned invalid JSON.") from None
    if not isinstance(payload,dict) or payload.get("status")!="success":
        raise UpstoxAPIError("Upstox returned an unsuccessful response.")
    return payload

def _validate_key(key: str)->None:
    if not isinstance(key,str) or "|" not in key or not key.strip():
        raise ValueError("Provide a valid Upstox instrument key, e.g. NSE_EQ|INE848E01016.")

def fetch_historical_candles(instrument_key: str,unit: str,interval: int,to_date: date,
                             from_date: date|None=None,token: str|None=None)->list[dict[str,Any]]:
    _validate_key(instrument_key)
    if unit not in UNITS or isinstance(interval,bool) or interval not in UNITS[unit]:
        raise ValueError("Unsupported historical candle unit/interval.")
    if from_date and from_date>to_date: raise ValueError("from_date must be on or before to_date.")
    path=f"/v3/historical-candle/{quote(instrument_key,safe='')}/{unit}/{interval}/{to_date.isoformat()}"
    if from_date: path+="/"+from_date.isoformat()
    rows=_get(path,{},token).get("data",{}).get("candles",[])
    if not isinstance(rows,list): raise UpstoxAPIError("Unexpected historical candle response.")
    result=[]
    for row in rows:
        if not isinstance(row,list) or len(row)<6: raise UpstoxAPIError("Malformed candle received.")
        result.append({"open_time":str(row[0]),"open":float(row[1]),"high":float(row[2]),
            "low":float(row[3]),"close":float(row[4]),"volume":float(row[5]),
            "open_interest":row[6] if len(row)>6 else None,"source":"upstox_api_v3",
            "instrument_key":instrument_key})
    return sorted(result,key=lambda item:item["open_time"])

def fetch_ohlc(instrument_key: str,interval: str="1d",token: str|None=None)->dict[str,Any]:
    _validate_key(instrument_key)
    if interval not in {"1d","I1","I30"}: raise ValueError("OHLC interval must be 1d, I1, or I30.")
    data=_get("/v3/market-quote/ohlc",{"instrument_key":instrument_key,"interval":interval},token).get("data",{})
    if not isinstance(data,dict) or not data: raise UpstoxAPIError("No OHLC quote returned for this instrument.")
    return {"instrument_key":instrument_key,"source":"upstox_api_v3","data":next(iter(data.values()))}
