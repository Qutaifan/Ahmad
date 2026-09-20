#!/usr/bin/env python3
# Debug volume data
import json
import urllib.request
import urllib.parse

def fetch(symbol, interval, limit=500):
    params = {'symbol': symbol, 'interval': interval, 'limit': limit}
    try:
        data = json.loads(urllib.request.urlopen(
            f'https://fapi.binance.com/fapi/v1/klines?{urllib.parse.urlencode(params)}', timeout=30
        ).read())
        return [float(k[5]) for k in data]
    except Exception as e:
        return []

for pair in ['SOLUSDT', 'BTCUSDT', 'ETHUSDT', 'LINKUSDT']:
    vols = fetch(pair, '15m', 30)
    print(f"{pair}:")
    print(f"  Last 5 volumes: {[round(v) for v in vols[-5:]]}")
    print(f"  SMA20 (bars 10-29): {round(sum(vols[-21:-1])/20)}")
    print(f"  Latest/SMA20: {vols[-1]/sum(vols[-21:-1])*20:.2f}x")
    print()