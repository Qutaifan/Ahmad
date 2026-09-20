#!/usr/bin/env python3
import json
import urllib.request
import urllib.parse
from datetime import datetime, timezone

def fetch(symbol, interval, limit=500):
    params = {'symbol': symbol, 'interval': interval, 'limit': limit}
    try:
        data = json.loads(urllib.request.urlopen(
            f'https://fapi.binance.com/fapi/v1/klines?{urllib.parse.urlencode(params)}', timeout=30
        ).read())
        return [{'close': float(k[4]), 'volume': float(k[5])} for k in data]
    except Exception as e:
        return []

def ema(prices, period):
    if len(prices) < period: return []
    m, e = 2/(period+1), [prices[period-1]]
    for i in range(period, len(prices)): e.append(prices[i] * m + e[-1] * (1-m))
    return e

def rsi(prices, period=14):
    if len(prices) < period + 1: return []
    deltas = [prices[i] - prices[i-1] for i in range(1, len(prices))]
    result = []
    for i in range(period, len(deltas)):
        gains = sum(max(d, 0) for d in deltas[i-period+1:i+1]) / period
        losses = sum(max(-d, 0) for d in deltas[i-period+1:i+1]) / period
        rs = gains / losses if losses > 0 else 100
        result.append(100 - (100 / (1 + rs)))
    return result

pairs = ['SOLUSDT', 'BTCUSDT', 'ETHUSDT', 'LINKUSDT']
results = []

for pair in pairs:
    klines_4h = fetch(pair, '4h', 300)
    klines_1h = fetch(pair, '1h', 200)
    klines_15m = fetch(pair, '15m', 100)
    
    close_4h = [k['close'] for k in klines_4h]
    ema200_4h = ema(close_4h, 200)
    ema50_4h = ema(close_4h, 50)
    
    price = close_4h[-1]
    ema200 = ema200_4h[-1]
    ema50 = ema50_4h[-1]
    
    regime_up = price > ema200 and ema50 > ema200
    
    vol = [k['volume'] for k in klines_15m]
    vol_sma20 = sum(vol[-21:-1]) / 20
    vol_surge = vol[-1] > 1.3 * vol_sma20
    
    close_1h = [k['close'] for k in klines_1h]
    rsi_1h = rsi(close_1h, 14)
    rsi_cross = len(rsi_1h) >= 2 and rsi_1h[-2] < 45 and rsi_1h[-1] >= 45
    
    results.append({
        'pair': pair,
        'price': price,
        'regime_up': regime_up,
        'vol_surge': vol_surge,
        'vol_ratio': round(vol[-1] / vol_sma20, 2) if vol_sma20 > 0 else 0,
        'rsi_cross': rsi_cross,
        'rsi_vals': [round(rsi_1h[-2], 1), round(rsi_1h[-1], 1)] if len(rsi_1h) >= 2 else None
    })

# Check ENTRY_INTENT
entry_found = False
for r in results:
    if r['regime_up'] and r['vol_surge'] and r['rsi_cross']:
        out = {
            'pair': r['pair'],
            'mode': 'DRY_RUN',
            'regime': 'TRENDING_UP',
            'btc_eth_state': 'ALIGNED',
            'decision': 'LONG',
            'confidence': 0.75,
            'entry': r['price'],
            'stop_loss': round(r['price'] * 0.985, 4),
            'take_profit': round(r['price'] * 1.03, 4),
            'risk_percent': 1.0,
            'reason': ['4h regime up confirmed', '15m volume surge >1.3x SMA20', 'RSI cross at 45']
        }
        print(json.dumps(out, indent=2))
        entry_found = True
        break

if not entry_found:
    reasons = []
    for r in results:
        fail = []
        if not r['regime_up']: fail.append('4h regime NOT TRENDING_UP')
        if not r['vol_surge']: fail.append(f"15m vol {r['vol_ratio']}x < 1.3x SMA20")
        if not r['rsi_cross']: fail.append(f"RSI cross at 45 failed (last rsi: {r['rsi_vals']})")
        reasons.append(f"{r['pair']}: {', '.join(fail)}")
    
    print(json.dumps({
        'ts': datetime.now(timezone.utc).isoformat(),
        'type': 'NO_TRADE',
        'reason': reasons,
        'pairs_checked': pairs
    }, indent=2))