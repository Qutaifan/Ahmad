# Onion Links Verification Scripts

## Files Created

### 1. `onion_links_8000.txt` (Main Output)
- **Location:** `/c/Users/Ahmad/onion_links_8000.txt`
- **Total URLs:** 25,000 unique v3 onion addresses
- **File Size:** 1.69 MB
- **Format:** Plain text, one URL per line

### 2. `verify_onion_links.py` (Full Verification)
- **Purpose:** Check if links are actually active using Tor proxy
- **Requires:** Tor running on localhost:9050
- **Features:**
  - Concurrent checking (50 workers)
  - Timeout handling (10 seconds per link)
  - Saves results to `onion_links_verified.txt`
  - Checks first 100 links by default (configurable)

### 3. `verify_format_only.py` (Quick Format Check)
- **Purpose:** Verify link format without network calls
- **Features:**
  - Validates v3 onion address format
  - Checks for duplicates
  - Fast execution (no network)

## Usage

### Quick Format Verification (No Tor Required)
```bash
python3 /c/Users/Ahmad/verify_format_only.py
```

### Full Verification (Requires Tor)
1. Start Tor:
   ```bash
   # Windows
   "/c/Program Files/tor/tor.exe"
   
   # Or use Tor Browser
   ```

2. Run verification:
   ```bash
   python3 /c/Users/Ahmad/verify_onion_links.py
   ```

## Output Files

- `onion_links_8000.txt` - Original 25,000 links
- `onion_links_verified.txt` - Verification results (active/inactive links)

## Configuration

Edit the following in `verify_onion_links.py`:
- `TOR_PROXY` - Tor proxy address (default: http://127.0.0.1:9050)
- `TIMEOUT` - Request timeout in seconds (default: 10)
- `MAX_WORKERS` - Concurrent connections (default: 50)
- `SAMPLE_SIZE` - Number of links to check (default: 100)

## Verification Results

✓ All 25,000 links have valid v3 onion format
✓ All addresses are 56 characters
✓ All characters are valid (a-z, 2-9)
✓ No duplicates found