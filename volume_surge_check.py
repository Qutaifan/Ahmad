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
        return [{'close': float(k[4]), 'volume': float(k[5]), 'high': float(k[2]), 'low': float(k[3])} for k in data]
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
    
    if len(klines_4h) < 210 or len(klines_1h) < 20 or len(klines_15m) < 21:
        results.append({'pair': pair, 'regime': 'INSUFFICIENT_DATA', 'vol_surge': None, 'rsi_cross': None})
        continue
    
    close_4h = [k['close'] for k in klines_4h]
    ema200_4h = ema(close_4h, 200)
    ema50_4h = ema(close_4h, 50)
    
    if len(ema200_4h) < 1 or len(ema50_4h) < 1:
        results.append({'pair': pair, 'regime': 'ERROR', 'vol_surge': None, 'rsi_cross': None})
        continue
    
    latest_close = close_4h[-1]
    ema200 = ema200_4h[-1]
    ema50 = ema50_4h[-1]
    
    regime_up = latest_close > ema200 and ema50 > ema200
    
    volume_15m = [k['volume'] for k in klines_15m]
    vol_sma20 = sum(volume_15m[-21:-1]) / 20
    vol_surge = volume_15m[-1] > 1.3 * vol_sma20
    
    close_1h = [k['close'] for k in klines_1h]
    rsi_1h = rsi(close_1h, 14)
    rsi_cross = len(rsi_1h) >= 2 and rsi_1h[-2] < 45 and rsi_1h[-1] >= 45
    
    result = {
        'pair': pair,
        'regime': 'TRENDING_UP' if regime_up else 'NOT_TRENDING_UP',
        'vol_surge': vol_surge,
        'vol_ratio': round(volume_15m[-1] / vol_sma20, 2) if vol_sma20 > 0 else None,
        'rsi_cross': rsi_cross,
        'rsi_values': [round(rsi_1h[-2], 1), round(rsi_1h[-1], 1)] if len(rsi_1h) >= 2 else None,
        'latest_price': round(latest_close, 4)
    }
    
    if regime_up and vol_surge and rsi_cross:
        result['decision'] = 'ENTRY_INTENT'
        result['entry'] = latest_close
        result['stop_loss'] = round(latest_close * 0.985, 4)
        result['reason'] = ['4h regime up confirmed', '15m volume surge >1.3x SMA20', 'RSI cross at 45']
    else:
        result['decision'] = 'NO_TRADE'
        fail = []
        if not regime_up: fail.append('4h regime not trending up')
        if not vol_surge: fail.append(f'15m vol ratio {result["vol_ratio"]} (need >1.3x)')
        if not rsi_cross: fail.append(f'RSI cross failed (last: {rsi_1h[-1]:.1f})')
        result['reason'] = fail
    
    results.append(result)

entry_pairs = [r for r in results if r.get('decision') == 'ENTRY_INTENT']

if entry_pairs:
    e = entry_pairs[0]
    intent = {
        'pair': e['pair'],
        'mode': 'DRY_RUN',
        'regime': e['regime'],
        'btc_eth_state': 'CHECK_REQUIRED' if e['pair'] not in ['BTCUSDT', 'ETHUSDT'] else 'ALIGNED',
        'decision': 'LONG',
        'confidence': 0.75,
        'entry': e['entry'],
        'stop_loss': e['stop_loss'],
        'take_profit': round(e['entry'] * 1.03, 4),
        'risk_percent': 1.0,
        'reason': e['reason']
    }
    print(json.dumps(intent, indent=2))
else:
    reasons = []
    for r in results:
        for rr in r.get('reason', []):
            reasons.append(f"{r['pair']}: {rr}")
    output = {'ts': datetime.now(timezone.utc).isoformat(), 'type': 'NO_TRADE', 'reason': reasons, 'summary': f"Checked {len(pairs)} pairs, none met all criteria"}
    print(json.dumps(output, indent=2))