import re, urllib.request

def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode('utf-8','ignore')

print("===== TOR.TAXI th headers =====")
h = fetch('https://tor.taxi/')
ths = re.findall(r'<th[^>]*>(.*?)</th>', h, re.I|re.S)
print([re.sub(r'\s+',' ',t).strip() for t in ths])
# show one full <tr> to see name+link layout
trs = re.findall(r'<tr[^>]*>(.*?)</tr>', h, re.I|re.S)
print("num tr:", len(trs))
if trs:
    print("FIRST DATA TR snippet:\n", trs[1][:600])

print("\n===== DARK.FAIL =====")
d = fetch('https://dark.fail/')
# find a link with nearby text
ms = list(re.finditer(r'(.{0,120}?)(https?://[a-z2-7]{16,56}\.onion)', d, re.I))
print("num links:", len(ms))
for mm in ms[:3]:
    print("\n---", mm.group(2))
    print(mm.group(1)[-120:])
# look for name spans/labels
labels = re.findall(r'<[^>]+>[A-Za-z][A-Za-z0-9 .\-]{3,40}</[^>]+>', d)
print("\nsample labels:", labels[:20])
