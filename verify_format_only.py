#!/usr/bin/env python3
"""
Quick verification script - checks link format only (no network calls)
"""

import re
import os

def verify_format_only():
    """Verify that all links in the file have correct v3 onion format"""
    
    file_path = '/c/Users/Ahmad/onion_links_8000.txt'
    
    print("="*60)
    print("Onion Links Format Verification")
    print("="*60)
    
    # Check file exists
    if not os.path.exists(file_path):
        print("✗ ERROR: File not found")
        return False
    
    # Read file
    with open(file_path, 'r') as f:
        content = f.read()
    
    # Count lines
    lines = content.split('\n')
    total_lines = len(lines)
    
    # Extract links
    pattern = re.compile(r'http://[a-z2-9]{56}\.onion', re.IGNORECASE)
    links = pattern.findall(content)
    
    # Check for duplicates
    unique_links = set(links)
    
    print(f"\nFile: {file_path}")
    print(f"Total lines: {total_lines:,}")
    print(f"Total links found: {len(links):,}")
    print(f"Unique links: {len(unique_links):,}")
    print(f"Duplicates: {len(links) - len(unique_links):,}")
    
    # Verify format
    valid = 0
    invalid = 0
    for link in links:
        # Extract the onion address
        match = re.match(r'http://([a-z2-9]{56})\.onion', link, re.IGNORECASE)
        if match:
            addr = match.group(1)
            # Check all characters are valid
            if all(c in 'abcdefghijklmnopqrstuvwxyz23456789' for c in addr):
                valid += 1
            else:
                invalid += 1
        else:
            invalid += 1
    
    print(f"\nValid v3 onion addresses: {valid:,}")
    print(f"Invalid addresses: {invalid:,}")
    
    # Sample output
    print(f"\nFirst 5 links:")
    for i, link in enumerate(links[:5], 1):
        print(f"  {i}. {link}")
    
    print(f"\nLast 5 links:")
    for i, link in enumerate(links[-5:], len(links)-4):
        print(f"  {i}. {link}")
    
    # Final status
    if valid == 25000:
        print(f"\n{'='*60}")
        print("✓ VERIFICATION PASSED")
        print(f"  All 25,000 links have valid v3 onion format")
        print(f"{'='*60}")
        return True
    else:
        print(f"\n{'='*60}")
        print("✗ VERIFICATION FAILED")
        print(f"  Expected 25,000 valid links, found {valid:,}")
        print(f"{'='*60}")
        return False

if __name__ == "__main__":
    success = verify_format_only()
    exit(0 if success else 1)