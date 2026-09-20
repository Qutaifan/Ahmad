import re, urllib.request, sys

def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode('utf-8','ignore')

html = fetch('https://tor.taxi/')
matches = list(re.finditer(r'https?://[a-z2-7]{16,56}\.onion', html, re.I))
print("total links:", len(matches))
for m in matches[:4]:
    s = max(0, m.start()-350)
    e = min(len(html), m.end()+80)
    print("\n----- SNIPPET around", m.group(0), "-----")
    print(html[s:e])
