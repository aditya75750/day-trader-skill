from __future__ import annotations
import os
from datetime import date, timedelta
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from market_data.crypto_binance import fetch_klines
from market_data.upstox_india import UpstoxDataError, fetch_historical_candles, fetch_live_ohlc

st.set_page_config(page_title="Day Trader Research Terminal", page_icon="📈", layout="wide")
st.title("Day Trader — Research Terminal")
st.caption("Private research • Read-only market data • No broker orders")
with st.sidebar:
    market=st.selectbox("Market",["Crypto","NSE","BSE"])
    tf=st.selectbox("Timeframe",["1m","5m","15m","30m","1h","4h","1d"],index=2)
    st.caption("Upstox token: "+("configured" if os.getenv("UPSTOX_ACCESS_TOKEN") else "not configured"))
    if market=="Crypto":
        instrument=st.text_input("Binance symbol","BTCUSDT").strip().upper()
        days=30
    else:
        prefix="NSE_EQ" if market=="NSE" else "BSE_EQ"
        instrument=st.text_input("Upstox instrument key",prefix+"|").strip()
        days=st.slider("History (days)",5,90,30)
    load=st.button("Fetch market data",type="primary")
if load:
    try:
        if market=="Crypto":
            candles=fetch_klines(instrument,tf,300)
            quote=None
            source="Binance public Spot REST"
        else:
            if not instrument.startswith(prefix+"|") or instrument.endswith("|"):
                raise ValueError("Enter the exact Upstox "+prefix+" instrument key.")
            if tf.endswith("m"): unit,interval="minutes",int(tf[:-1])
            elif tf.endswith("h"): unit,interval="hours",int(tf[:-1])
            else: unit,interval="days",1
            end=date.today()
            candles=fetch_historical_candles(instrument,unit,interval,end,end-timedelta(days=days))
            quote=fetch_live_ohlc(instrument,"I1")
            source="Upstox V3"
        st.session_state["candles"]=candles
        st.session_state["quote"]=quote
        st.session_state["source"]=source
        st.session_state["instrument"]=instrument
    except (ValueError,UpstoxDataError) as exc: st.error(str(exc))
    except Exception as exc: st.error("Request failed: "+str(exc))
rows=st.session_state.get("candles")
if not rows:
    st.info("Select a market and fetch data. For NSE/BSE, use an Upstox instrument key and locally configured access token.")
    st.stop()
df=pd.DataFrame(rows)
df["open_time"]=pd.to_datetime(df["open_time"],utc=True).dt.tz_convert("UTC" if market=="Crypto" else "Asia/Kolkata")
df=df.sort_values("open_time").reset_index(drop=True)
close=df.close.astype(float)
df["EMA 20"]=close.ewm(span=20,adjust=False).mean()
df["EMA 50"]=close.ewm(span=50,adjust=False).mean()
delta=close.diff()
gain=delta.clip(lower=0).ewm(alpha=1/14,adjust=False,min_periods=14).mean()
loss=(-delta.clip(upper=0)).ewm(alpha=1/14,adjust=False,min_periods=14).mean()
df["RSI 14"]=100-100/(1+gain/loss.replace(0,float("nan")))
quote=st.session_state.get("quote")
if quote:
    live=quote.get("live_ohlc") or {}
    a,b,c,d=st.columns(4)
    a.metric("Last price",f"₹{quote.get('last_price',0):,.2f}")
    b.metric("Day open",f"₹{live.get('open',0):,.2f}" if live else "—")
    c.metric("Day high",f"₹{live.get('high',0):,.2f}" if live else "—")
    d.metric("Day low",f"₹{live.get('low',0):,.2f}" if live else "—")
a,b,c,d=st.columns(4)
a.metric("Instrument",st.session_state["instrument"])
b.metric("Latest close",f"{close.iloc[-1]:,.2f}")
c.metric("EMA 20",f"{df['EMA 20'].iloc[-1]:,.2f}")
v=df["RSI 14"].iloc[-1]
d.metric("RSI 14",f"{v:.2f}" if pd.notna(v) else "—")
st.subheader("Candlestick chart")
fig=go.Figure()
fig.add_trace(go.Candlestick(x=df.open_time,open=df.open,high=df.high,low=df.low,close=df.close,name="OHLC"))
fig.add_trace(go.Scatter(x=df.open_time,y=df["EMA 20"],name="EMA 20"))
fig.add_trace(go.Scatter(x=df.open_time,y=df["EMA 50"],name="EMA 50"))
fig.update_layout(height=540,xaxis_rangeslider_visible=False)
st.plotly_chart(fig,use_container_width=True)
st.subheader("RSI (14)")
rf=go.Figure(go.Scatter(x=df.open_time,y=df["RSI 14"],name="RSI"))
rf.add_hline(y=70,line_dash="dash"); rf.add_hline(y=30,line_dash="dash")
rf.update_layout(height=220,yaxis_range=[0,100])
st.plotly_chart(rf,use_container_width=True)
st.subheader("Latest candles")
st.dataframe(df.tail(30).sort_values("open_time",ascending=False),use_container_width=True,hide_index=True)
st.caption(st.session_state["source"]+" · Request-time snapshot; not a trade recommendation.")
