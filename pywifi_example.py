#!/usr/bin/env python3
"""
pywifi_example.py
Requires: pip install pywifi
Note: pywifi support is platform-dependent and may require system libs.
"""

import time
from pywifi import PyWiFi, const

def scan_pywifi(timeout=5):
    wifi = PyWiFi()
    iface = wifi.interfaces()[0]
    iface.scan()
    time.sleep(timeout)
    results = iface.scan_results()
    networks = []
    for r in results:
        networks.append({
            "ssid": r.ssid or "<hidden>",
            "bssid": r.bssid,
            "signal": r.signal,   # RSSI in dBm (negative values)
            "akm": r.akm
        })
    return networks

if __name__ == "__main__":
    nets = scan_pywifi()
    if not nets:
        print("No networks found (or pywifi not supported on this system).")
    else:
        for n in sorted(nets, key=lambda x: x["signal"], reverse=True):
            print(f"{n['ssid']}\t{n['bssid']}\t{n['signal']}")
