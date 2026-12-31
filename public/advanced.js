const byId=id=>document.getElementById(id);
const fmtNum=(value,d=2)=>Number.isFinite(value)?value.toLocaleString('en-US',{maximumFractionDigits:d}):'—';
function safeText(value){return String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
async function runConfluence(){
 const button=byId('runConfluence'),symbol=byId('symbol').value.trim().toUpperCase();
 button.disabled=true;button.textContent='Analysing closed candles…';byId('confluenceStatus').textContent='Fetching multi-timeframe data';
 try{
  const params=new URLSearchParams({symbol,timeframes:'15m,1h,4h'});
  const response=await fetch('/api/analysis?'+params,{headers:{accept:'application/json'}});
  const result=await response.json();if(!response.ok)throw new Error(result.error||'Analysis request failed');
  byId('confluenceStatus').textContent=result.alignment;
  byId('confluenceSummary').innerHTML='<div class="confluence-lead"><div><span class="eyebrow">MULTI-TIMEFRAME READ</span><h3>'+safeText(result.alignment)+'</h3><p>'+safeText(result.symbol)+' · Closed candles only · Binance Spot</p></div><div class="score-ring"><strong>'+result.overallScore+'</strong><span>net score</span></div></div>';
  byId('confluenceRows').innerHTML=result.frames.map(frame=>'<article class="tf-card"><div class="tf-top"><b>'+safeText(frame.timeframe)+'</b><span class="bias '+frame.bias.toLowerCase()+'">'+safeText(frame.bias)+'</span></div><div class="tf-metrics"><div><small>Close</small><b>'+fmtNum(frame.close,5)+'</b></div><div><small>RSI 14</small><b>'+fmtNum(frame.rsi14,1)+'</b></div><div><small>ATR 14</small><b>'+fmtNum(frame.atr14,5)+'</b></div><div><small>Volume / avg</small><b>'+fmtNum(frame.volumeRatio,2)+'x</b></div></div><div class="tf-reasons">'+frame.reasons.map(reason=>'<span>'+safeText(reason)+'</span>').join('')+'</div></article>').join('');
  byId('confluenceLimits').innerHTML=result.limitations.map(item=>'<li>'+safeText(item)+'</li>').join('');
 }catch(error){byId('confluenceStatus').textContent='Analysis unavailable';byId('confluenceSummary').textContent=error.message;byId('confluenceRows').innerHTML='';byId('confluenceLimits').innerHTML=''}
 finally{button.disabled=false;button.textContent='Run multi-timeframe analysis'}
}
byId('runConfluence')?.addEventListener('click',runConfluence);
