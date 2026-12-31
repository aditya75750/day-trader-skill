const ALLOWED = new Set(['1m','3m','5m','15m','30m','1h','2h','4h','6h','8h','12h','1d','3d','1w']);
const json = (res, status, body) => res.status(status).setHeader('Cache-Control','no-store').json(body);
function ema(values, period) {
  if (values.length < period) return null;
  let current = values.slice(0, period).reduce((a,b)=>a+b,0)/period;
  const alpha = 2/(period+1);
  for (let i=period;i<values.length;i++) current=values[i]*alpha+current*(1-alpha);
  return current;
}
function rsi(values, period=14) {
  if (values.length <= period) return null;
  let gain=0, loss=0;
  for(let i=1;i<=period;i++){const d=values[i]-values[i-1];gain+=Math.max(d,0);loss+=Math.max(-d,0)}
  gain/=period; loss/=period;
  for(let i=period+1;i<values.length;i++){const d=values[i]-values[i-1];gain=(gain*(period-1)+Math.max(d,0))/period;loss=(loss*(period-1)+Math.max(-d,0))/period}
  return loss===0?(gain===0?50:100):gain===0?0:100-100/(1+gain/loss);
}
function atr(rows, period=14) {
  if(rows.length<period) return null;
  const tr=rows.map((c,i)=>Math.max(c.high-c.low,Math.abs(c.high-(rows[i-1]?.close??c.close)),Math.abs(c.low-(rows[i-1]?.close??c.close))));
  let value=tr.slice(0,period).reduce((a,b)=>a+b,0)/period;
  for(let i=period;i<tr.length;i++) value=((period-1)*value+tr[i])/period;
  return value;
}
function summarize(rows, timeframe) {
  const close=rows.map(x=>x.close), last=rows.at(-1), e20=ema(close,20), e50=ema(close,50), r=rsi(close), a=atr(rows);
  const fast=ema(close,12), slow=ema(close,26);
  const macdLine=fast===null||slow===null?null:fast-slow;
  const macdHistory=close.map((_,i)=>{const f=ema(close.slice(0,i+1),12),s=ema(close.slice(0,i+1),26);return f===null||s===null?null:f-s}).filter(Number.isFinite);
  const signal=macdHistory.length>=9?ema(macdHistory,9):null;
  const avgVol=rows.slice(-21,-1).reduce((s,x)=>s+x.volume,0)/Math.max(1,Math.min(20,rows.length-1));
  const volumeRatio=avgVol>0?last.volume/avgVol:null;
  let score=0, reasons=[];
  if(e20!==null&&e50!==null){if(e20>e50){score+=2;reasons.push('EMA 20 above EMA 50')}else{score-=2;reasons.push('EMA 20 below EMA 50')}}
  if(e20!==null){if(last.close>e20){score++;reasons.push('Close above EMA 20')}else{score--;reasons.push('Close below EMA 20')}}
  if(r!==null){if(r>=50&&r<=70){score++;reasons.push('RSI supports positive momentum')}else if(r<50){score--;reasons.push('RSI below 50')}else reasons.push('RSI above 70: momentum extended')}
  if(macdLine!==null&&signal!==null){if(macdLine>signal){score++;reasons.push('MACD above signal')}else{score--;reasons.push('MACD below signal')}}
  if(volumeRatio!==null&&volumeRatio>=1.2) reasons.push('Volume above recent average');
  const bias=score>=2?'Bullish':score<=-2?'Bearish':'Mixed';
  return {timeframe,candleTime:last.open_time,close:last.close,ema20:e20,ema50:e50,rsi14:r,atr14:a,macd:macdLine,macdSignal:signal,volumeRatio,score,maxScore:5,bias,reasons};
}
export default async function handler(req,res){
  if(req.method!=='GET') return json(res,405,{error:'Method not allowed'});
  const symbol=String(req.query.symbol||'BTCUSDT').toUpperCase();
  const timeframes=String(req.query.timeframes||'15m,1h,4h').split(',').map(x=>x.trim());
  if(!/^[A-Z0-9]{5,20}$/.test(symbol)) return json(res,400,{error:'Invalid crypto symbol'});
  if(timeframes.length<1||timeframes.length>4||timeframes.some(x=>!ALLOWED.has(x))) return json(res,400,{error:'Use 1 to 4 supported Binance timeframes'});
  try{
    const results=await Promise.all(timeframes.map(async timeframe=>{
      const url=new URL('https://api.binance.com/api/v3/klines');url.search=new URLSearchParams({symbol,interval:timeframe,limit:'220'});
      const response=await fetch(url,{headers:{accept:'application/json'},signal:AbortSignal.timeout(12000)});
      if(!response.ok) throw new Error('Binance request failed for '+timeframe+' (HTTP '+response.status+')');
      const raw=await response.json();if(!Array.isArray(raw)||raw.length<60) throw new Error('Insufficient candles for '+timeframe);
      // Binance's last kline may still be forming. Exclude it from closed-candle analysis.
      const rows=raw.slice(0,-1).map(x=>({open_time:new Date(x[0]).toISOString(),open:+x[1],high:+x[2],low:+x[3],close:+x[4],volume:+x[5]}));
      if(rows.some(x=>![x.open,x.high,x.low,x.close,x.volume].every(Number.isFinite)||x.high<Math.max(x.open,x.close,x.low)||x.low>Math.min(x.open,x.close,x.high)||x.volume<0)) throw new Error('Invalid candle data for '+timeframe);
      return summarize(rows,timeframe);
    }));
    const total=results.reduce((s,x)=>s+x.score,0), bullish=results.filter(x=>x.bias==='Bullish').length,bearish=results.filter(x=>x.bias==='Bearish').length;
    const alignment=bullish===results.length?'Bullish alignment':bearish===results.length?'Bearish alignment':'Mixed alignment';
    return json(res,200,{symbol,source:'Binance Spot public API',method:'closed-candle multi-timeframe confluence',alignment,overallScore:total,frames:results,limitations:['Rule-based confluence only; not AI prediction or a probability of profit.','Indicators can lag and can disagree across timeframes.','Spot candle analysis does not include order-book depth, funding, open interest, or derivatives positioning.','No trade execution is available.']});
  }catch(error){return json(res,502,{error:error instanceof Error?error.message:'Market analysis unavailable'});}
}
