import re, urllib.request

def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode('utf-8','ignore')

html = fetch('https://daunt.link/')
matches = list(re.finditer(r'https?://[a-z2-7]{16,56}\.onion', html, re.I))
print("total links:", len(matches))
# Show a few snippets with th headers
for m in matches[:5]:
    s = max(0, m.start()-250)
    e = min(len(html), m.end()+60)
    print("\n----- around", m.group(0), "-----")
    print(html[s:e])
# Show th occurrences
ths = re.findall(r'<th[^>]*>(.*?)</th>', html, re.I|re.S)
print("\n=== TH HEADERS ===", ths[:30])
