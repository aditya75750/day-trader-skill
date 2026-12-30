"""Read-only Streamlit research dashboard for NSE/BSE."""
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
    default="NSE_EQ|INE848E01016" if exchange=="NSE" else ""
    instrument=st.text_input("Upstox instrument key",default,placeholder="BSE_EQ|... or NSE_EQ|...")
    tf=st.selectbox("Timeframe",["1 minute","5 minutes","15 minutes","30 minutes","1 hour","1 day"])
    days=st.slider("Historical days",1,30,7)
    refresh=st.button("Fetch / refresh",type="primary")
mapping={"1 minute":("minutes",1),"5 minutes":("minutes",5),"15 minutes":("minutes",15),"30 minutes":("minutes",30),"1 hour":("hours",1),"1 day":("days",1)}
unit,interval=mapping[tf]
selection=(exchange,instrument,tf,days)
if not instrument:
    st.info("Enter a valid instrument key for the selected exchange. Use the Upstox instrument master; NSE and BSE keys are different.")
elif not os.getenv("UPSTOX_ACCESS_TOKEN"):
    st.warning("Set UPSTOX_ACCESS_TOKEN in your local PowerShell session, then restart this app.")
    st.code('$env:UPSTOX_ACCESS_TOKEN="YOUR_TOKEN"\npy -3.11 -m streamlit run dashboard.py',language="powershell")
else:
    if refresh or st.session_state.get("selection")!=selection:
        try:
            end=date.today()
            candles=fetch_historical_candles(instrument,unit,interval,end,end-timedelta(days=days))
            quote=fetch_ohlc(instrument,"1d")
            st.session_state["candles"]=candles
            st.session_state["quote"]=quote
            st.session_state["selection"]=selection
        except (ValueError,UpstoxAPIError,OSError) as exc:
            st.error(f"Market data error: {exc}")
    rows=st.session_state.get("candles",[]) if st.session_state.get("selection")==selection else []
    if rows:
        df=pd.DataFrame(rows)
        df["open_time"]=pd.to_datetime(df["open_time"],utc=True).dt.tz_convert("Asia/Kolkata")
        closes=df["close"].astype(float).tolist()
        df["EMA 20"]=ema(closes,20); df["EMA 50"]=ema(closes,50); df["RSI 14"]=rsi(closes,14)
        md=macd(closes); df["MACD"]=md["macd"]; df["MACD Signal"]=md["signal"]
        last=df.iloc[-1]
        q=st.session_state.get("quote",{}).get("data",{})
        last_price=q.get("last_price",last["close"])
        a,b,c,d=st.columns(4)
        a.metric("Last traded price",f"₹{float(last_price):,.2f}")
        b.metric("Latest candle close",f"₹{last['close']:,.2f}")
        c.metric("RSI 14","—" if pd.isna(last["RSI 14"]) else f"{last['RSI 14']:.1f}")
        d.metric("Candles loaded",str(len(df)))
        st.caption(f"Upstox V3 • {exchange} • {instrument} • Latest candle: {last['open_time']}")
        fig=go.Figure([go.Candlestick(x=df.open_time,open=df.open,high=df.high,low=df.low,close=df.close,name="OHLC")])
        fig.add_trace(go.Scatter(x=df.open_time,y=df["EMA 20"],name="EMA 20"))
        fig.add_trace(go.Scatter(x=df.open_time,y=df["EMA 50"],name="EMA 50"))
        fig.update_layout(height=580,xaxis_rangeslider_visible=False,template="plotly_dark")
        st.plotly_chart(fig,use_container_width=True)
        left,right=st.columns(2)
        with left:
            rf=go.Figure(go.Scatter(x=df.open_time,y=df["RSI 14"],name="RSI"))
            rf.add_hline(y=70,line_dash="dash"); rf.add_hline(y=30,line_dash="dash")
            rf.update_layout(height=260,yaxis_range=[0,100],template="plotly_dark"); st.plotly_chart(rf,use_container_width=True)
        with right:
            mf=go.Figure(); mf.add_trace(go.Scatter(x=df.open_time,y=df.MACD,name="MACD"))
            mf.add_trace(go.Scatter(x=df.open_time,y=df["MACD Signal"],name="Signal"))
            mf.update_layout(height=260,template="plotly_dark"); st.plotly_chart(mf,use_container_width=True)
        with st.expander("Raw candle data"): st.dataframe(df,use_container_width=True)
        st.download_button("Download candles CSV",df.to_csv(index=False),"market_candles.csv","text/csv")
    elif st.session_state.get("selection")==selection:
        st.warning("No candles returned. Check instrument key, access permissions and date range.")
st.warning("Research only. Quote refresh is request-based, not a continuous WebSocket stream. Data can be delayed or incomplete. No orders can be placed.")
