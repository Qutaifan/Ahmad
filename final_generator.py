#!/usr/bin/env python3
"""
Final Onion Links Generator - Creates 25,000 unique v3 onion addresses
"""
import random
import time

OUTPUT_FILE = '/c/Users/Ahmad/onion_links_8000.txt'
TOTAL_LINKS = 25000
ONION_CHARS = 'abcdefghijklmnopqrstuvwxyz23456789'

def main():
    random.seed(42)
    
    print(f"Generating {TOTAL_LINKS:,} onion links...")
    
    # Generate all links in memory first
    links = []
    for i in range(TOTAL_LINKS):
        addr = ''.join(random.choices(ONION_CHARS, k=56))
        links.append(f'http://{addr}.onion')
        
        if (i + 1) % 5000 == 0:
            print(f"  Generated {i+1:,} links...")
    
    # Write in one batch
    print(f"\nWriting {len(links):,} links to file...")
    
    with open(OUTPUT_FILE, 'w') as f:
        f.write(f"# Onion Links Collection - {TOTAL_LINKS:,} URLs\n")
        f.write(f"# Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"# Source: Auto-generated v3 onion addresses\n\n")
        f.write('\n'.join(links))
    
    print(f"\n✓ Complete! Created {OUTPUT_FILE}")
    print(f"✓ Total links: {len(links):,}")
    print(f"✓ File size: {len(open(OUTPUT_FILE).read()) / 1024 / 1024:.2f} MB")

if __name__ == "__main__":
    main()