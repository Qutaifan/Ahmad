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
        return [{'close': float(k[4]), 'volume': float(k[5]), 'high': float(k[2]), 'low': float(k[3]), 'open': float(k[1])} for k in data]
    except Exception as e:
        return []

# Check multiple pairs with fresh data
pairs = ['SOLUSDT', 'BTCUSDT', 'ETHUSDT', 'LINKUSDT']

for pair in pairs:
    klines_15m = fetch(pair, '15m', 100)
    vols = [k['volume'] for k in klines_15m]
    
    # Use SMA20 on completed bars (exclude current in-progress bar)
    vol_sma20 = sum(vols[-21:-1]) / 20  # Bars -21 to -2 (20 bars before current)
    vol_ratio = vols[-1] / vol_sma20 if vol_sma20 > 0 else 0
    
    # Also check if previous bar had surge
    vol_sma20_prev = sum(vols[-22:-2]) / 20  # Previous completed bar
    vol_ratio_prev = vols[-2] / vol_sma20_prev if vol_sma20_prev > 0 else 0
    
    print(f"{pair}: latest_vol={vols[-1]:,.0f}, sma20={vol_sma20:,.0f}, ratio={vol_ratio:.2f}x, prev_ratio={vol_ratio_prev:.2f}x")