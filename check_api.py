import json, urllib.request, urllib.parse
data = json.loads(urllib.request.urlopen('https://fapi.binance.com/fapi/v1/klines?symbol=SOLUSDT&interval=15m&limit=10', timeout=10).read())
for k in data[:3]:
    print(f'close={k[4]}, volume={k[5]}, quote_vol={k[7]}')