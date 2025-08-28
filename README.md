# Project 8 — Wi-Fi Network Scanner
=================================

What:
- Simple scanner to list visible Wi-Fi SSIDs and signal strength.

## Files:
- scanner.py          : Cross-platform scanner using netsh/nmcli/iwlist
- pywifi_example.py   : Optional example using the pywifi library
- requirements.txt    : Optional dependencies (pywifi)

## Requirements:
- Python 3.7+
- On Windows: nothing extra (uses built-in netsh)
- On Linux:
  - Preferred: NetworkManager with `nmcli`
  - Fallback: `iwlist` (from `wireless-tools`) - requires sudo

### NOTE: you should Turn on your "privacy location" on your pc

## Usage:
- Basic run:
    python scanner.py

- Export to CSV:
    python scanner.py --csv results.csv

- Using pywifi:
    pip install -r requirements.txt
    python pywifi_example.py

## Notes:
- On Linux, `iwlist` requires root to see all networks: `sudo python scanner.py`
- Output formats differ by platform. You may standardize/normalize signals later.
- Respect local laws and network owner privacy — scanning for networks is generally allowed, but do not attempt to connect to networks without permission.

## Enhancements you can add:
- GUI (Tkinter / Flask web UI)
- Realtime updating / periodic scanning and history log
- Visual signal bars and color-coded strengths
- Export to JSON or PDF
- Mapping of RSSI to approximate distance (rough estimate)
- Add BSSID, channel, frequency, and security type parsing
- Cross-platform packaging with PyInstaller
