#!/usr/bin/env python3
"""
scanner.py
Cross-platform Wi-Fi network scanner using system tools:
- Windows: uses `netsh wlan show networks mode=Bssid`
- Linux: prefers `nmcli -f SSID,SIGNAL,SECURITY dev wifi list`, falls back to `iwlist`
Outputs a table and can export to CSV with --csv filename
"""

import platform
import subprocess
import re
import csv
import argparse
from shutil import which
from datetime import datetime

def run_command(cmd):
    try:
        output = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL)
        return output.decode(errors="ignore")
    except subprocess.CalledProcessError:
        return ""

def parse_windows(output):
    networks = []
    ssid = None
    security = "Open"

    for line in output.splitlines():
        line = line.strip()

        if line.startswith("SSID ") and ":" in line:
            # New SSID block
            parts = line.split(":", 1)
            ssid = parts[1].strip() or "<hidden>"
            security = "Open"  # reset security (default)

        elif line.startswith("Authentication") and ":" in line:
            security = line.split(":", 1)[1].strip()

        elif line.startswith("Signal") and ":" in line and ssid:
            sig = line.split(":", 1)[1].strip()
            # ✅ Add one row PER BSSID signal
            networks.append({"ssid": ssid, "signal": sig, "security": security})

    return networks

def parse_nmcli(output):
    # nmcli -f SSID,SIGNAL,SECURITY dev wifi list
    networks = []
    for line in output.splitlines():
        line = line.strip()
        if not line or line.lower().startswith("ssid"):
            continue
        # nmcli separates columns by multiple spaces; split max 2
        parts = re.split(r"\s{2,}", line)
        if len(parts) >= 2:
            ssid = parts[0].strip() or "<hidden>"
            signal = parts[1].strip()
            sec = parts[2].strip() if len(parts) > 2 else ""
            networks.append({"ssid": ssid, "signal": signal, "security": sec})
    return networks

def parse_iwlist(output):
    # Parse simplified iwlist output: look for ESSID and Quality
    networks = []
    current = {}
    for line in output.splitlines():
        line = line.strip()
        if "ESSID:" in line:
            m = re.search(r'ESSID:"(.*)"', line)
            current["ssid"] = m.group(1) if m else "<hidden>"
        if "Quality=" in line:
            # Quality=70/70  Signal level=-39 dBm
            m = re.search(r"Quality=(\d+/\d+)", line)
            q = m.group(1) if m else ""
            current["signal"] = q
        if line.startswith("Cell ") and current:
            # Begin of new cell, push previous
            if "ssid" in current or "signal" in current:
                networks.append(current)
            current = {}
    if current and (("ssid" in current) or ("signal" in current)):
        networks.append(current)
    return networks

def scan_windows():
    out = run_command("netsh wlan show networks mode=Bssid")
    return parse_windows(out)

def scan_linux():
    # prefer nmcli
    if which("nmcli"):
        out = run_command("nmcli -f SSID,SIGNAL,SECURITY dev wifi list")
        return parse_nmcli(out)
    elif which("iwlist"):
        out = run_command("sudo iwlist scanning")
        return parse_iwlist(out)
    else:
        return []

def pretty_print(networks):
    if not networks:
        print("No networks found or required system tool not available.")
        return
    # compute columns
    headers = ["SSID", "Signal", "Security"]
    rows = []
    for n in networks:
        rows.append([
            str(n.get("ssid", "") or ""),
            str(n.get("signal", "") or ""),
            str(n.get("security", "") or "")
        ])
    widths = [max(len(str(r[i])) for r in rows + [headers]) + 2 for i in range(len(headers))]
    fmt = "".join("{:<" + str(w) + "}" for w in widths)
    print(fmt.format(*headers))
    print("-" * sum(widths))
    for r in rows:
        print(fmt.format(*r))

def export_csv(networks, filename):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["timestamp", "ssid", "signal", "security"])
        writer.writeheader()
        ts = datetime.utcnow().isoformat()
        for n in networks:
            row = {
                "timestamp": ts,
                "ssid": n.get("ssid", ""),
                "signal": n.get("signal", ""),
                "security": n.get("security", "")
            }
            writer.writerow(row)
    print(f"Exported {len(networks)} rows to {filename}")

def main():
    parser = argparse.ArgumentParser(description="Wi-Fi Network Scanner (Windows/Linux)")
    parser.add_argument("--csv", help="Export results to CSV file")
    args = parser.parse_args()

    os_name = platform.system()
    print(f"Platform detected: {os_name}")
    if os_name == "Windows":
        networks = scan_windows()
    elif os_name == "Linux":
        networks = scan_linux()
    else:
        print("Unsupported OS. This script supports Windows and Linux.")
        return

    pretty_print(networks)
    if args.csv:
        export_csv(networks, args.csv)

if __name__ == "__main__":
    main()
