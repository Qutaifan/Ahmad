#!/usr/bin/env python3
import subprocess, sys, os, time

input_file = r'C:\Users\Ahmad\onions_raw\combined.txt'
output_file = r'C:\Users\Ahmad\onions_raw\live_all.txt'
proxy = 'socks5h://127.0.0.1:9050'
timeout = 15  # seconds

def check_onion(url):
    url = url.strip()
    if not url:
        return None
    # Ensure http:// prefix if missing
    if not url.startswith('http'):
        url = 'http://' + url
    try:
        # Use curl with socks5 proxy
        cmd = ['curl', '-s', '-o', '/dev/null', '--max-time', str(timeout),
               '--socks5-hostname', proxy, '-w', '%{http_code}', '-A', 'Mozilla/5.0', url]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout+5)
        code = result.stdout.strip()
        if code.isdigit() and 200 <= int(code) < 400:
            return url
        else:
            return None
    except Exception as e:
        return None

def main():
    with open(input_file, 'r', encoding='utf-8') as f:
        urls = [line.strip() for line in f if line.strip()]
    total = len(urls)
    print(f"Total URLs to check: {total}")
    live = []
    for i, url in enumerate(urls, 1):
        if i % 50 == 0 or i == total:
            print(f"Progress: {i}/{total}")
        res = check_onion(url)
        if res:
            live.append(res)
            print(f"  LIVE: {res}")
        # small delay to avoid overwhelming Tor
        time.sleep(0.05)
    with open(output_file, 'w', encoding='utf-8') as f:
        for u in live:
            f.write(u + '\n')
    print(f"\nFinished. Live count: {len(live)}")
    print(f"Saved to {output_file}")

if __name__ == '__main__':
    main()