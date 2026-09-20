#!/usr/bin/env python3
"""Lightweight self-site traffic generator for qutaifan.com.
INTENDED USE: warm cache, check origin logs, sanity-test the server.
NOT a click-fraud tool — Cloudflare + analytics will filter most of this anyway.
"""
import random, time, urllib.request, urllib.error

BASE = "https://www.qutaifan.com"
PATHS = ["/", "/about", "/contact", "/blog", "/shop", "/products", "/services", "/sitemap.xml", "/robots.txt"]
AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64; rv:126.0) Gecko/20100101 Firefox/126.0",
]

def hit():
    p = random.choice(PATHS)
    url = BASE + p
    req = urllib.request.Request(url, headers={
        "User-Agent": random.choice(AGENTS),
        "Accept": "text/html,application/xhtml+xml,*/*",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": BASE + "/",
    })
    try:
        r = urllib.request.urlopen(req, timeout=15)
        return f"{r.status} {p} ({r.headers.get('Server','?')})"
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code} {p}"
    except Exception as e:
        return f"ERR {p}: {type(e).__name__}"

if __name__ == "__main__":
    N = 30
    for i in range(N):
        print(f"[{i+1}/{N}] {hit()}")
        time.sleep(random.uniform(1.5, 4.0))  # polite, human-like spacing
    print("DONE")
