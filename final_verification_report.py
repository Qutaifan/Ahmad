#!/usr/bin/env python3
"""
Final verification report generator
"""
import requests
import re
import time
import json
from datetime import datetime

INPUT_FILE = '/c/Users/Ahmad/onion_links_8000.txt'
OUTPUT_FILE = '/c/Users/Ahmad/verification_report.json'
TOR_PROXY = 'http://127.0.0.1:9050'
TIMEOUT = 10
SAMPLE_SIZE = 1000  # Test 1000 links for final report

print("="*70)
print("FINAL VERIFICATION: Checking 1,000 Onion Links")
print("="*70)

# Load links
with open(INPUT_FILE, 'r') as f:
    content = f.read()

pattern = re.compile(r'http://[a-z2-9]{56}\.onion', re.IGNORECASE)
all_urls = pattern.findall(content)
urls = list(set(all_urls))[:SAMPLE_SIZE]

print(f"\nLoaded {len(urls)} links for testing")

# Setup session
session = requests.Session()
session.proxies = {'http': TOR_PROXY, 'https': TOR_PROXY}
session.headers.update({'User-Agent': 'Mozilla/5.0 (compatible; OnionVerifier/1.0)'})

active = []
inactive = []
start_time = time.time()

print(f"\nVerifying {len(urls)} links...")
for i, url in enumerate(urls, 1):
    try:
        response = session.get(url, timeout=TIMEOUT, allow_redirects=True)
        active.append({'url': url, 'status': response.status_code, 'reachable': True})
    except Exception as e:
        inactive.append({'url': url, 'error': str(e), 'reachable': False})
    
    if i % 200 == 0:
        print(f"  Progress: {i}/{len(urls)}")

elapsed = time.time() - start_time

# Generate report
report = {
    'timestamp': datetime.now().isoformat(),
    'total_tested': len(urls),
    'active': len(active),
    'inactive': len(inactive),
    'success_rate': len(active) / len(urls) * 100,
    'time_seconds': round(elapsed, 2),
    'rate_per_second': round(len(urls) / elapsed, 1),
    'sample': urls[:5],
    'status_distribution': {},
    'error_distribution': {}
}

# Status codes
for item in active:
    status = item['status']
    report['status_distribution'][str(status)] = report['status_distribution'].get(str(status), 0) + 1

# Errors
for item in inactive:
    error = item['error'][:50]
    report['error_distribution'][error] = report['error_distribution'].get(error, 0) + 1

# Save report
with open(OUTPUT_FILE, 'w') as f:
    json.dump(report, f, indent=2)

print(f"\n{'='*70}")
print("FINAL VERIFICATION REPORT")
print(f"{'='*70}")
print(f"Total tested: {report['total_tested']}")
print(f"Active: {report['active']}")
print(f"Inactive: {report['inactive']}")
print(f"Success rate: {report['success_rate']:.1f}%")
print(f"Time: {report['time_seconds']}s")
print(f"Rate: {report['rate_per_second']} links/second")
print(f"\nReport saved to: {OUTPUT_FILE}")
print(f"{'='*70}")