import re, urllib.request

def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode('utf-8','ignore')

html = fetch('https://daunt.link/')
# Find the dready entry and show 1200 chars before its link (category + name likely there)
m = re.search(r'http://dreadytofatroptsdj6io7l3xptbet6onoyno2yv7jicoxknyazubrad\.onion', html)
if m:
    s = max(0, m.start()-1400)
    print(html[s:m.end()])
print("\n\n=== look for category-like attributes ===")
for pat in [r'data-category="[^"]*"', r'category[^>]{0,40}', r'class="[^"]*cat[^"]*"']:
    found = re.findall(pat, html, re.I)
    print(pat, "->", found[:10])
