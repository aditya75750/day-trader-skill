const json = (res, status, body) => res.status(status).json(body);
const SYMBOL = /^[A-Z0-9]{5,20}$/;
export default async function handler(req, res) {
  res.setHeader('Cache-Control', 's-maxage=5, stale-while-revalidate=10');
  if (req.method !== 'GET') return json(res, 405, { error: 'Method not allowed' });
  const symbol = String(req.query.symbol || 'BTCUSDT').toUpperCase();
  if (!SYMBOL.test(symbol)) return json(res, 400, { error: 'Invalid symbol' });
  try {
    const base = 'https://api.binance.com/api/v3/';
    const [tickerResponse, depthResponse] = await Promise.all([
      fetch(base + 'ticker/24hr?symbol=' + encodeURIComponent(symbol), { signal: AbortSignal.timeout(10000) }),
      fetch(base + 'depth?symbol=' + encodeURIComponent(symbol) + '&limit=20', { signal: AbortSignal.timeout(10000) })
    ]);
    if (!tickerResponse.ok || !depthResponse.ok) return json(res, 502, { error: 'Binance market overview request failed' });
    const [ticker, depth] = await Promise.all([tickerResponse.json(), depthResponse.json()]);
    if (!Array.isArray(depth.bids) || !Array.isArray(depth.asks)) return json(res, 502, { error: 'Unexpected order book response' });
    const bids = depth.bids.map(([price, quantity]) => ({ price: Number(price), quantity: Number(quantity) }));
    const asks = depth.asks.map(([price, quantity]) => ({ price: Number(price), quantity: Number(quantity) }));
    const bidQty = bids.reduce((sum, level) => sum + level.quantity, 0);
    const askQty = asks.reduce((sum, level) => sum + level.quantity, 0);
    const bestBid = bids[0]?.price ?? null;
    const bestAsk = asks[0]?.price ?? null;
    const mid = bestBid && bestAsk ? (bestBid + bestAsk) / 2 : null;
    return json(res, 200, {
      source: 'binance_spot_public', symbol,
      ticker: { lastPrice: Number(ticker.lastPrice), priceChangePercent: Number(ticker.priceChangePercent), highPrice: Number(ticker.highPrice), lowPrice: Number(ticker.lowPrice), quoteVolume: Number(ticker.quoteVolume), count: Number(ticker.count) },
      orderBook: { bids, asks, bestBid, bestAsk, spread: bestBid && bestAsk ? bestAsk - bestBid : null, spreadPercent: mid ? ((bestAsk - bestBid) / mid) * 100 : null, bidQuantity: bidQty, askQuantity: askQty, imbalance: bidQty + askQty ? (bidQty - askQty) / (bidQty + askQty) : 0 }
    });
  } catch { return json(res, 502, { error: 'Unable to retrieve public Binance market overview' }); }
}
