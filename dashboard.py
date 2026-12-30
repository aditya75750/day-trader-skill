"""Read-only Streamlit research dashboard."""
from datetime import date,timedelta
import os
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from market_data.upstox import UpstoxAPIError,fetch_historical_candles,fetch_ohlc
from market_data.indicators import ema,rsi,macd

st.set_page_config(page_title="Day Trader Research Terminal",layout="wide")
st.title("Day Trader Research Terminal")
st.caption("Private read-only NSE/BSE research • Live order execution disabled")
with st.sidebar:
    exchange=st.selectbox("Exchange",["NSE","BSE"])
    default="NSE_EQ|INE848E01016" if exchange=="NSE" else "BSE_EQ|INE848E01016"
    instrument=st.text_input("Upstox instrument key",default)
    tf=st.selectbox("Timeframe",["1 minute","5 minutes","15 minutes","30 minutes","1 hour","1 day"])
    days=st.slider("Historical days",1,30,7)
    refresh=st.button("Fetch / refresh",type="primary")
mapping={"1 minute":("minutes",1),"5 minutes":("minutes",5),"15 minutes":("minutes",15),"30 minutes":("minutes",30),"1 hour":("hours",1),"1 day":("days",1)}
unit,interval=mapping[tf]
if not os.getenv("UPSTOX_ACCESS_TOKEN"):
    st.warning("Set UPSTOX_ACCESS_TOKEN in your local PowerShell session, then restart this app.")
    st.code('$env:UPSTOX_ACCESS_TOKEN="YOUR_TOKEN"\npy -3.11 -m streamlit run dashboard.py',language="powershell")
else:
    if refresh or "candles" not in st.session_state or st.session_state.get("instrument")!=instrument:
        try:
            end=date.today()
            st.session_state["candles"]=fetch_historical_candles(instrument,unit,interval,end,end-timedelta(days=days))
            st.session_state["quote"]=fetch_ohlc(instrument,"1d")
            st.session_state["instrument"]=instrument
        except (ValueError,UpstoxAPIError,OSError) as exc: st.error(f"Market data error: {exc}")
    rows=st.session_state.get("candles",[])
    if rows and st.session_state.get("instrument")==instrument:
        df=pd.DataFrame(rows)
        df["open_time"]=pd.to_datetime(df["open_time"],utc=True).dt.tz_convert("Asia/Kolkata")
        closes=df["close"].astype(float).tolist()
        df["EMA 20"]=ema(closes,20); df["EMA 50"]=ema(closes,50); df["RSI 14"]=rsi(closes,14)
        md=macd(closes); df["MACD"]=md["macd"]; df["MACD Signal"]=md["signal"]
        last=df.iloc[-1]
        a,b,c,d=st.columns(4)
        a.metric("Latest close",f"₹{last['close']:,.2f}")
        b.metric("Volume",f"{last['volume']:,.0f}")
        c.metric("RSI 14","—" if pd.isna(last["RSI 14"]) else f"{last['RSI 14']:.1f}")
        d.metric("Candles",str(len(df)))
        st.caption(f"Upstox V3 • {instrument} • {last['open_time']}")
        fig=go.Figure([go.Candlestick(x=df.open_time,open=df.open,high=df.high,low=df.low,close=df.close)])
        fig.add_trace(go.Scatter(x=df.open_time,y=df["EMA 20"],name="EMA 20"))
        fig.add_trace(go.Scatter(x=df.open_time,y=df["EMA 50"],name="EMA 50"))
        fig.update_layout(height=580,xaxis_rangeslider_visible=False,template="plotly_dark")
        st.plotly_chart(fig,use_container_width=True)
        l,r=st.columns(2)
        with l:
            rf=go.Figure(go.Scatter(x=df.open_time,y=df["RSI 14"],name="RSI"))
            rf.add_hline(y=70,line_dash="dash"); rf.add_hline(y=30,line_dash="dash")
            rf.update_layout(height=260,yaxis_range=[0,100],template="plotly_dark"); st.plotly_chart(rf,use_container_width=True)
        with r:
            mf=go.Figure(); mf.add_trace(go.Scatter(x=df.open_time,y=df.MACD,name="MACD"))
            mf.add_trace(go.Scatter(x=df.open_time,y=df["MACD Signal"],name="Signal"))
            mf.update_layout(height=260,template="plotly_dark"); st.plotly_chart(mf,use_container_width=True)
        with st.expander("Candles"): st.dataframe(df,use_container_width=True)
        st.download_button("Download CSV",df.to_csv(index=False),"candles.csv","text/csv")
st.warning("Data may be delayed or unavailable. Verify timestamps. This application cannot submit orders.")
