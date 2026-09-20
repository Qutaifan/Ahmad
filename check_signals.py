import json

def ta_ema(prices, period):
    if len(prices) < period:
        return []
    multiplier = 2 / (period + 1)
    ema = [prices[period - 1]]
    for i in range(period, len(prices)):
        ema.append(prices[i] * multiplier + ema[-1] * (1 - multiplier))
    return ema

def ta_rsi(prices, period=14):
    if len(prices) < period + 1:
        return []
    deltas = [prices[i] - prices[i-1] for i in range(1, len(prices))]
    rsi = []
    for i in range(len(deltas)):
        if i < period:
            continue
        gains = sum(max(d, 0) for d in deltas[i-period+1:i+1]) / period
        losses = sum(max(-d, 0) for d in deltas[i-period+1:i+1]) / period
        if losses == 0:
            rsi.append(100.0)
        else:
            rs = gains / losses
            rsi.append(100 - (100 / (1 + rs)))
    return rsi

pairs = ['SOL', 'BTC', 'ETH', 'LINK']
results = []

for pair in pairs:
    pair_lower = pair.lower()
    
    with open(f'/tmp/{pair_lower}_4h.json') as f:
        klines_4h = json.load(f)
    with open(f'/tmp/{pair_lower}_1h.json') as f:
        klines_1h = json.load(f)
    with open(f'/tmp/{pair_lower}_15m.json') as f:
        klines_15m = json.load(f)
    
    close_4h = [float(k[4]) for k in klines_4h]
    close_1h = [float(k[4]) for k in klines_1h]
    volume_15m = [float(k[5]) for k in klines_15m]
    
    ema50_4h = ta_ema(close_4h, 50)
    ema200_4h = ta_ema(close_4h, 200)
    
    regime_up = False
    regime = "OTHER"
    if len(ema50_4h) >= 1 and len(ema200_4h) >= 1:
        close_4h_curr = close_4h[-1]
        ema50_curr = ema50_4h[-1]
        ema200_curr = ema200_4h[-1]
        regime_up = close_4h_curr > ema200_curr and ema50_curr > ema200_curr
        regime = "TRENDING_UP" if regime_up else ("TRENDING_DOWN" if close_4h_curr < ema200_curr and ema50_curr < ema200_curr else "OTHER")
    
    rsi_1h = ta_rsi(close_1h, 14)
    rsi_cross_up = False
    if len(rsi_1h) >= 2:
        rsi_cross_up = rsi_1h[-2] < 45 and rsi_1h[-1] >= 45
    
    vol_ratio = 0
    vol_surge = False
    if len(volume_15m) >= 21:
        vol_sma20 = sum(volume_15m[-21:-1]) / 20
        vol_ratio = volume_15m[-1] / vol_sma20
        vol_surge = vol_ratio > 1.3
    
    results.append({
        'pair': pair + 'USDT',
        'regime': regime,
        'regime_up': regime_up,
        'rsi_prev': round(rsi_1h[-2], 2) if len(rsi_1h) >= 2 else None,
        'rsi_curr': round(rsi_1h[-1], 2) if len(rsi_1h) >= 1 else None,
        'rsi_cross_up': rsi_cross_up,
        'volume_ratio': round(vol_ratio, 2),
        'volume_surge': vol_surge,
        'all_met': regime_up and rsi_cross_up and vol_surge
    })

print(json.dumps(results, indent=2))

# Check for ENTRY_INTENT
for r in results:
    if r['all_met']:
        print(json.dumps({
            "ts": "2024-12-19T10:30:00Z",
            "type": "ENTRY_INTENT",
            "pair": r['pair'],
            "regime": r['regime'],
            "rsi_cross": f"{r['rsi_prev']} -> {r['rsi_curr']}",
            "volume_ratio": r['volume_ratio'],
            "reason": ["4h regime up confirmed", "15m volume > 1.3x SMA20", "RSI cross at 45"]
        }, indent=2))