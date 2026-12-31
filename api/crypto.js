const intervals = new Set(['1m','3m','5m','15m','30m','1h','2h','4h','6h','8h','12h','1d','3d','1w','1M']);
export default async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method !== 'GET') return res.status(405).json({ error: 'Method not allowed' });
  const symbol = String(req.query.symbol || 'BTCUSDT').toUpperCase();
  const interval = String(req.query.timeframe || '1h');
  const limit = Number(req.query.limit || 300);
  if (!/^[A-Z0-9]{5,20}$/.test(symbol) || !intervals.has(interval) || !Number.isInteger(limit) || limit < 50 || limit > 1000) return res.status(400).json({ error: 'Invalid symbol, timeframe or candle count' });
  try {
    const url = new URL('https://api.binance.com/api/v3/klines');
    url.search = new URLSearchParams({ symbol, interval, limit: String(limit) });
    const response = await fetch(url, { headers: { accept: 'application/json' }, signal: AbortSignal.timeout(12000) });
    if (!response.ok) return res.status(502).json({ error: 'Binance market-data request failed (HTTP ' + response.status + ')' });
    const rows = await response.json();
    if (!Array.isArray(rows)) return res.status(502).json({ error: 'Unexpected Binance response' });
    const candles = rows.map(x => ({ open_time: new Date(x[0]).toISOString(), open: +x[1], high: +x[2], low: +x[3], close: +x[4], volume: +x[5] }));
    return res.status(200).json({ source: 'binance_spot_public', symbol, timeframe: interval, candles });
  } catch { return res.status(502).json({ error: 'Unable to retrieve public crypto candles' }); }
}
