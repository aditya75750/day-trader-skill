"""AstraTrade multi-market research terminal. No live order execution."""
from __future__ import annotations
import hmac, os
from datetime import date, timedelta
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from market_data.indicators import ema, rsi, macd
from market_data.analysis import atr
from market_data.backtest import run_backtest
from market_data.crypto_binance import fetch_klines
from market_data.paper_trading import PaperBroker
from market_data.trade_plan import build_trade_plan
from market_data.upstox import UpstoxAPIError, fetch_historical_candles, fetch_ohlc

st.set_page_config(page_title="AstraTrade | Research Terminal", page_icon="📈", layout="wide")

def setting(name):
    try:
        return str(st.secrets.get(name, os.getenv(name, "")))
    except Exception:
        return os.getenv(name, "")

def login():
    expected = setting("APP_PASSWORD")
    if not expected:
        st.error("App access is not configured. Add APP_PASSWORD in hosting secrets.")
        st.stop()
    if st.session_state.get("auth_ok"):
        return
    st.title("ASTRATRADE · Private Research Terminal")
    password = st.text_input("Access password", type="password")
    if st.button("Unlock terminal", type="primary"):
        if hmac.compare_digest(password, expected):
            st.session_state.auth_ok = True
            st.rerun()
        st.error("Incorrect password.")
    st.caption("Private research workspace · No live order execution")
    st.stop()

login()
st.markdown("""
<style>
.stApp{background:radial-gradient(ellipse at 10% 0%,#172a40 0%,#0b1220 48%,#080d17 100%);color:#e8eef8}
.block-container{padding-top:1.4rem;max-width:1500px}
[data-testid="stSidebar"]{background:#0d1727}
[data-testid="stMetric"]{background:#111d2e;border:1px solid #263a52;padding:13px;border-radius:12px}
</style>
""", unsafe_allow_html=True)
st.title("ASTRATRADE  /  RESEARCH TERMINAL")
st.caption("Multi-market analysis · Risk-first planning · Historical simulation")
st.warning("RESEARCH / PAPER MODE ONLY — live order execution is not available.")

market, risk, backtest, paper = st.tabs(["📊 Markets & Signals","🛡️ Risk & Trade Plan","🧪 Backtesting","📝 Paper Trading"])
with market:
    c1,c2,c3,c4=st.columns([1,1,1,1])
    venue=c1.selectbox("Market",["Crypto · Binance Spot","India · NSE/BSE"])
    candles=[]
    label=""
    if venue.startswith("Crypto"):
        symbol=c2.text_input("Symbol","BTCUSDT").upper().strip()
        tf=c3.selectbox("Timeframe",["1m","5m","15m","30m","1h","4h","1d"],index=4)
        limit=c4.slider("Candles",50,1000,300,50)
        if st.button("Load crypto market data",type="primary"):
            try:
                candles=fetch_klines(symbol,tf,limit)
                st.session_state["candles"]=candles
                st.session_state["market_label"]=f"{symbol} · {tf} · Binance public Spot"
            except Exception as exc: st.error(f"Market data request failed: {exc}")
    else:
        exchange=c2.selectbox("Exchange",["NSE","BSE"])
        instrument=c3.text_input("Upstox instrument key","NSE_EQ|INE848E01016" if exchange=="NSE" else "")
        tf=c4.selectbox("Timeframe",["1 minute","5 minutes","15 minutes","30 minutes","1 hour","1 day"],index=2)
        days=st.slider("History (days)",1,30,7)
        if st.button("Load India market data",type="primary"):
            token=setting("UPSTOX_ACCESS_TOKEN")
            if not token: st.error("Add UPSTOX_ACCESS_TOKEN to hosting secrets.")
            elif not instrument: st.error("Enter a valid exchange instrument key.")
            else:
                try:
                    mapping={"1 minute":("minutes",1),"5 minutes":("minutes",5),"15 minutes":("minutes",15),"30 minutes":("minutes",30),"1 hour":("hours",1),"1 day":("days",1)}
                    unit,count=mapping[tf]; end=date.today()
                    candles=fetch_historical_candles(instrument,unit,count,end,end-timedelta(days=days),token=token)
                    quote=fetch_ohlc(instrument,"1d",token=token)
                    st.session_state["quote"]=quote.get("data",{})
                    st.session_state["candles"]=candles
                    st.session_state["market_label"]=f"{exchange} · {instrument} · {tf} · Upstox V3"
                except (ValueError,UpstoxAPIError,OSError) as exc: st.error(f"Market data request failed: {exc}")
    candles=st.session_state.get("candles",[])
    if candles:
        df=pd.DataFrame(candles)
        df["time"]=pd.to_datetime(df["open_time"],utc=True).dt.tz_convert("Asia/Kolkata")
        close=df.close.astype(float).tolist()
        df["EMA 20"]=ema(close,20); df["EMA 50"]=ema(close,50); df["RSI 14"]=rsi(close,14)
        df["ATR 14"]=atr(df.high.tolist(),df.low.tolist(),close,14)
        md=macd(close); df["MACD"]=md["macd"]; df["MACD Signal"]=md["signal"]
        last=df.iloc[-1]; quote=st.session_state.get("quote",{})
        a,b,c,d=st.columns(4)
        a.metric("Last price",f"{float(quote.get('last_price',last.close)):,.2f}")
        b.metric("RSI · 14","—" if pd.isna(last["RSI 14"]) else f"{last['RSI 14']:.1f}")
        c.metric("ATR · 14","—" if pd.isna(last["ATR 14"]) else f"{last['ATR 14']:.3f}")
        d.metric("Candles loaded",str(len(df)))
        st.caption(st.session_state.get("market_label","Market data"))
        fig=go.Figure(go.Candlestick(x=df.time,open=df.open,high=df.high,low=df.low,close=df.close,name="Price"))
        fig.add_trace(go.Scatter(x=df.time,y=df["EMA 20"],name="EMA 20"))
        fig.add_trace(go.Scatter(x=df.time,y=df["EMA 50"],name="EMA 50"))
        fig.update_layout(height=520,template="plotly_dark",xaxis_rangeslider_visible=False)
        st.plotly_chart(fig,use_container_width=True)
        x,y=st.columns(2)
        with x:
            rf=go.Figure(go.Scatter(x=df.time,y=df["RSI 14"],name="RSI")); rf.add_hline(y=70,line_dash="dash");rf.add_hline(y=30,line_dash="dash")
            rf.update_layout(title="RSI",height=260,template="plotly_dark",yaxis_range=[0,100]);st.plotly_chart(rf,use_container_width=True)
        with y:
            mf=go.Figure();mf.add_trace(go.Scatter(x=df.time,y=df.MACD,name="MACD"));mf.add_trace(go.Scatter(x=df.time,y=df["MACD Signal"],name="Signal"))
            mf.update_layout(title="MACD",height=260,template="plotly_dark");st.plotly_chart(mf,use_container_width=True)
        with st.expander("Candle data"): st.dataframe(df,use_container_width=True,hide_index=True)
        st.download_button("Download candles CSV",df.to_csv(index=False),"market_candles.csv","text/csv")
    else: st.info("Select a market and load data to view charts and indicators.")

with risk:
    st.subheader("ATR-based hypothetical trade plan")
    st.caption("Calculation only. Not a trade recommendation or execution instruction.")
    a,b,c=st.columns(3)
    direction=a.selectbox("Direction",["long","short"])
    entry=a.number_input("Reference entry",min_value=0.01,value=100.0)
    av=a.number_input("ATR value",min_value=0.01,value=2.0)
    equity=b.number_input("Account equity",min_value=1.0,value=100000.0,step=1000.0)
    risk_pct=b.slider("Risk per idea (%)",0.1,5.0,1.0,0.1)
    mult=c.number_input("Stop distance · ATR multiple",min_value=0.1,value=1.5)
    rr=c.number_input("Reward / risk",min_value=0.1,value=2.0)
    cap=c.number_input("Max notional (0 = none)",min_value=0.0,value=0.0)
    if st.button("Calculate trade plan",type="primary"):
        try:
            p=build_trade_plan(direction=direction,entry_price=entry,atr_value=av,account_equity=equity,risk_fraction=risk_pct/100,stop_atr_multiple=mult,reward_risk=rr,max_notional=cap or None)
            a,b,c,d=st.columns(4);a.metric("Stop loss",f"{p['stop_loss']:,.3f}");b.metric("Take profit",f"{p['take_profit']:,.3f}");c.metric("Units",f"{p['units']:,.4f}");d.metric("Estimated risk",f"{p['estimated_price_risk']:,.2f}")
            st.json(p)
        except ValueError as exc: st.error(str(exc))

with backtest:
    st.subheader("EMA crossover historical simulation")
    candles=st.session_state.get("candles",[])
    if candles:
        df=pd.DataFrame(candles)
        a,b,c=st.columns(3)
        fast=a.number_input("Fast EMA",2,50,12); slow=b.number_input("Slow EMA",5,200,26)
        cash=c.number_input("Initial cash",100.0,value=100000.0,step=1000.0)
        qty=st.number_input("Fixed quantity",min_value=0.000001,value=1.0,format="%.6f")
        fee=st.number_input("Fee per side (%)",min_value=0.0,value=0.10)/100
        slip=st.number_input("Slippage per side (%)",min_value=0.0,value=0.05)/100
        if st.button("Run backtest",type="primary"):
            if fast>=slow: st.error("Fast EMA must be smaller than slow EMA.")
            else:
                signals=[int(f is not None and s is not None and f>s) for f,s in zip(ema(df.close.tolist(),int(fast)),ema(df.close.tolist(),int(slow)))]
                try:
                    result=run_backtest(candles,signals,initial_cash=cash,quantity=qty,fee_rate=fee,slippage_rate=slip)
                    a,b,c,d=st.columns(4);a.metric("Net P&L",f"{result['net_pnl']:,.2f}");b.metric("Return",f"{result['total_return']*100:.2f}%");c.metric("Max drawdown",f"{result['max_drawdown']*100:.2f}%");d.metric("Trades",str(result["trade_count"]))
                    st.dataframe(pd.DataFrame(result["trades"]),use_container_width=True,hide_index=True)
                except ValueError as exc: st.error(str(exc))
    else: st.info("Load market candles first in Markets & Signals.")

with paper:
    st.subheader("Paper broker · simulated fills only")
    st.caption("In-memory session; resets when the app session ends. No external orders are sent.")
    if "paper_broker" not in st.session_state: st.session_state["paper_broker"]=PaperBroker(100000.0)
    broker=st.session_state["paper_broker"]
    a,b,c=st.columns(3)
    qty=a.number_input("Quantity",min_value=0.000001,value=1.0,key="paper_qty")
    price=b.number_input("Simulated fill price",min_value=0.01,value=100.0,key="paper_price")
    action=c.selectbox("Action",["Buy","Sell"])
    if st.button("Submit paper trade",type="primary"):
        try:
            broker.buy(qty,price,date.today().isoformat()) if action=="Buy" else broker.sell(qty,price,date.today().isoformat())
            st.success("Paper trade recorded. No external order sent.")
        except ValueError as exc: st.error(str(exc))
    snap=broker.snapshot(price)
    a,b,c,d=st.columns(4);a.metric("Paper cash",f"{snap['cash']:,.2f}");b.metric("Position",f"{snap['position_quantity']:,.6f}");c.metric("Realized net P&L",f"{snap['realized_net_pnl']:,.2f}");d.metric("Fees paid",f"{snap['fees_paid']:,.2f}")
    if snap["ledger"]: st.dataframe(pd.DataFrame(snap["ledger"]),use_container_width=True,hide_index=True)
    if st.button("Reset paper account"): st.session_state["paper_broker"]=PaperBroker(100000.0);st.rerun()

st.divider()
st.caption("AstraTrade · Data may be delayed or incomplete. No broker order endpoints or live execution. Historical simulations do not predict future results.")
