#!/usr/bin/env python3
import json
import urllib.request
import urllib.parse

BASE_URL = "https://fapi.binance.com/fapi/v1"

def fetch_klines(symbol, interval, limit=200):
    params = {"symbol": symbol, "interval": interval, "limit": limit}
    url = f"{BASE_URL}/klines?{urllib.parse.urlencode(params)}"
    data = json.loads(urllib.request.urlopen(url, timeout=15).read())
    return [{"close": float(k[4]), "volume": float(k[5])} for k in data]

pairs = ["SOLUSDT", "BTCUSDT", "ETHUSDT", "LINKUSDT"]
for pair in pairs:
    klines_15m = fetch_klines(pair, "15m", 50)
    if len(klines_15m) >= 21:
        volume = [k["volume"] for k in klines_15m]
        vol_sma20 = sum(volume[-21:-1]) / 20  # SMA20 excluding latest
        vol_sma20_with_latest = sum(volume[-20:]) / 20  # SMA20 including latest
        print(f"{pair}:")
        print(f"  Latest volume: {volume[-1]:.0f}")
        print(f"  SMA20 (no latest): {vol_sma20:.0f}")
        print(f"  SMA20 (with latest): {vol_sma20_with_latest:.0f}")
        print(f"  Ratio vs SMA20: {volume[-1]/vol_sma20:.2f}x")
        print(f"  Ratio vs full SMA20: {volume[-1]/vol_sma20_with_latest:.2f}x")
