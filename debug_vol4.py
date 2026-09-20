#!/usr/bin/env python3
# Debug: show detailed volume check for all pairs
import json
import urllib.request
import urllib.parse

def fetch(symbol, interval, limit=500):
    params = {'symbol': symbol, 'interval': interval, 'limit': limit}
    try:
        data = json.loads(urllib.request.urlopen(
            f'https://fapi.binance.com/fapi/v1/klines?{urllib.parse.urlencode(params)}', timeout=30
        ).read())
        return [{'close': float(k[4]), 'volume': float(k[5])} for k in data]
    except Exception as e:
        return []

for pair in ['SOLUSDT', 'BTCUSDT', 'ETHUSDT', 'LINKUSDT']:
    klines_15m = fetch(pair, '15m', 100)
    vol = [k['volume'] for k in klines_15m]
    vol_sma20 = sum(vol[-21:-1]) / 20
    vol_ratio = vol[-1] / vol_sma20 if vol_sma20 > 0 else 0
    print(f"{pair}: vol_ratio={vol_ratio:.2f}, surge={vol[-1] > 1.3*vol_sma20}")