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

# Debug: Check SOLUSDT volume
klines_15m = fetch('SOLUSDT', '15m', 50)
vols = [k['volume'] for k in klines_15m]
print("SOLUSDT 15m volumes (last 25):")
for i, v in enumerate(vols[-25:]):
    print(f"  bar {len(vols)-25+i}: {v:,.0f}")
print(f"\nLatest volume: {vols[-1]:,.0f}")
print(f"SMA20 (last 20 bars): {sum(vols[-21:-1])/20:,.0f}")
print(f"Ratio: {vols[-1]/(sum(vols[-21:-1])/20):.2f}x")