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

def ema(prices, period):
    if len(prices) < period: return []
    m, e = 2/(period+1), [prices[period-1]]
    for i in range(period, len(prices)):
        e.append(prices[i] * m + e[-1] * (1-m))
    return e

def rsi(prices, period=14):
    if len(prices) < period + 1: return []
    deltas = [prices[i] - prices[i-1] for i in range(1, len(prices))]
    rsi_vals = []
    for i in range(len(deltas)):
        if i < period: continue
        gains = sum(max(d, 0) for d in deltas[i-period+1:i+1]) / period
        losses = sum(max(-d, 0) for d in deltas[i-period+1:i+1]) / period
        if losses == 0:
            rsi_vals.append(100.0)
        else:
            rs = gains / losses
            rsi_vals.append(100 - (100 / (1 + rs)))
    return rsi_vals

pairs = ["SOLUSDT", "BTCUSDT", "ETHUSDT", "LINKUSDT"]
for pair in pairs:
    klines_4h = fetch_klines(pair, "4h", 300)
    close_4h = [k["close"] for k in klines_4h]
    ema50 = ema(close_4h, 50)
    ema200 = ema(close_4h, 200)
    
    rsi_vals = rsi(close_4h, 14)
    
    print(f"{pair}:")
    print(f"  Price: {close_4h[-1]:.2f}, EMA200: {ema200[-1]:.2f}, EMA50: {ema50[-1]:.2f}")
    print(f"  Regime_UP: {close_4h[-1] > ema200[-1] and ema50[-1] > ema200[-1]}")
    print(f"  RSI prev: {rsi_vals[-2]:.2f}, RSI curr: {rsi_vals[-1]:.2f}")
    print(f"  RSI_cross_45: {len(rsi_vals) >= 2 and rsi_vals[-2] < 45 and rsi_vals[-1] >= 45}")
    print()
