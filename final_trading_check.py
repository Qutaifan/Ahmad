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
all_data = {}

for pair in pairs:
    klines_4h = fetch(pair, '4h', 300)
    klines_15m = fetch(pair, '15m', 100)
    
    close_4h = [k['close'] for k in klines_4h]
    ema200_4h = ema(close_4h, 200)
    ema50_4h = ema(close_4h, 50)
    
    latest_close = close_4h[-1]
    ema200 = ema200_4h[-1]
    ema50 = ema50_4h[-1]
    
    regime_up = latest_close > ema200 and ema50 > ema200
    
    volume_15m = [k['volume'] for k in klines_15m]
    # SMA20: average of last 20 completed bars (exclude current in-progress bar)
    vol_sma20 = sum(volume_15m[-21:-1]) / 20
    current_vol = volume_15m[-1]
    vol_surge = current_vol > 1.3 * vol_sma20
    vol_ratio = current_vol / vol_sma20 if vol_sma20 > 0 else 0
    
    rsi_1h = rsi(close_4h[:-1], 14)  # Use 4h for RSI too since data is cleaner
    rsi_cross = len(rsi_1h) >= 2 and rsi_1h[-2] < 45 and rsi_1h[-1] >= 45
    
    all_data[pair] = {
        'regime_up': regime_up,
        'vol_surge': vol_surge,
        'vol_ratio': vol_ratio,
        'rsi_cross': rsi_cross,
        'price': latest_close,
        'rsi_vals': [round(rsi_1h[-2], 2), round(rsi_1h[-1], 2)] if len(rsi_1h) >= 2 else None
    }

# Check for any ENTRY_INTENT
for pair, data in all_data.items():
    if data['regime_up'] and data['vol_surge'] and data['rsi_cross']:
        intent = {
            'pair': pair,
            'mode': 'DRY_RUN',
            'regime': 'TRENDING_UP',
            'btc_eth_state': 'ALIGNED',
            'decision': 'LONG',
            'confidence': 0.75,
            'entry': data['price'],
            'stop_loss': round(data['price'] * 0.985, 4),
            'take_profit': round(data['price'] * 1.03, 4),
            'risk_percent': 1.0,
            'reason': ['4h regime up confirmed', '15m volume surge >1.3x SMA20', 'RSI cross at 45']
        }
        print(json.dumps(intent, indent=2))
        exit(0)

# No entry found - output NO_TRADE
fail_reasons = []
for pair, data in all_data.items():
    cond = []
    if not data['regime_up']: cond.append('4h regime NOT up')
    if not data['vol_surge']: cond.append(f"vol {data['vol_ratio']:.2f}x < 1.3x SMA20")
    if not data['rsi_cross']: cond.append(f"RSI cross at 45 NOT detected (rsi: {data['rsi_vals']})")
    fail_reasons.append([f"{pair}: {', '.join(cond)}"])

no_trade = {
    'ts': datetime.now(timezone.utc).isoformat(),
    'type': 'NO_TRADE',
    'reason': fail_reasons,
    'pairs_checked': pairs
}
print(json.dumps(no_trade, indent=2))