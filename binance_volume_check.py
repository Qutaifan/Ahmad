import requests
import json

BASE_URL = "https://fapi.binance.com/fapi/v1"
pairs = ["SOLUSDT", "BTCUSDT", "ETHUSDT", "LINKUSDT"]

def get_klines(symbol, interval, limit=100):
    url = f"{BASE_URL}/klines"
    params = {"symbol": symbol, "interval": interval, "limit": limit}
    response = requests.get(url, params=params, timeout=10)
    return response.json()

def calc_rsi(closes, period=14):
    if len(closes) < period + 1:
        return 50
    gains = []
    losses = []
    for i in range(1, len(closes)):
        diff = closes[i] - closes[i-1]
        if diff > 0:
            gains.append(diff)
            losses.append(0)
        else:
            gains.append(0)
            losses.append(-diff)
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    if avg_loss == 0:
        return 100
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

results = []
for pair in pairs:
    # 4h data for regime
    data_4h = get_klines(pair, "4h", limit=50)
    closes_4h = [float(d[4]) for d in data_4h]
    ema20_4h = sum(closes_4h[-20:]) / 20  # simple approximation
    current_price = closes_4h[-1]
    prev_price = closes_4h[-2]
    regime_up = current_price > ema20_4h and current_price > prev_price
    
    # 15m data for volume and RSI
    data_15m = get_klines(pair, "15m", limit=50)
    vols_15m = [float(d[5]) for d in data_15m]
    closes_15m = [float(d[4]) for d in data_15m]
    
    sma20_vol = sum(vols_15m[-20:]) / 20
    current_vol = vols_15m[-1]
    vol_surge = current_vol > 1.3 * sma20_vol
    
    rsi_values = [calc_rsi(closes_15m[:i+15]) for i in range(15, len(closes_15m))]
    rsi_prev = rsi_values[-2] if len(rsi_values) >= 2 else 50
    rsi_current = rsi_values[-1]
    rsi_cross_45 = rsi_prev < 45 <= rsi_current
    
    results.append({
        "symbol": pair,
        "regime_up": regime_up,
        "vol_surge": vol_surge,
        "rsi_cross_45": rsi_cross_45,
        "current_price": current_price,
        "vol_ratio": round(current_vol / sma20_vol, 2) if sma20_vol > 0 else 0,
        "rsi_current": round(rsi_current, 1),
        "all_conditions_met": regime_up and vol_surge and rsi_cross_45
    })

print(json.dumps(results, indent=2))

# Output final decision
trade = [r for r in results if r["all_conditions_met"]]
if trade:
    t = trade[0]
    entry = {
        "pair": t["symbol"],
        "mode": "DRY_RUN",
        "regime": "TRENDING_UP",
        "volume_surge": f"{t['vol_ratio']}x SMA20",
        "decision": "ENTRY_INTENT",
        "entry": t["current_price"],
        "stop_loss": round(t["current_price"] * 0.97, 2),
        "take_profit": round(t["current_price"] * 1.04, 2),
        "confidence": 0.75,
        "reason": ["4h regime up confirmed", "15m volume surge", "RSI cross at 45"]
    }
    print("\nENTRY_INTENT:", json.dumps(entry))
else:
    no_trade = {
        "decision": "NO_TRADE",
        "reason": "No pair meets all three conditions: 4h regime up + 15m volume surge (1.3x SMA20) + RSI cross at 45"
    }
    for r in results:
        no_trade["breakdown"] = f"{r['symbol']}: regime_up={r['regime_up']}, vol_surge={r['vol_surge']} ({r['vol_ratio']}x), rsi_cross_45={r['rsi_cross_45']} (rsi={r['rsi_current']})"
        print(f"NO_TRADE breakdown: {no_trade['breakdown']}")