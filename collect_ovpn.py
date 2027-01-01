#!/usr/bin/env python3
"""Collect .ovpn files from the VPNGate public API.

The VPNGate server list is published as a CSV document. Each row contains one
VPN relay and its OpenVPN configuration encoded as Base64 in the last column
(OpenVPN_ConfigData_Base64). This script fetches that list, decodes every
configuration and writes one .ovpn file per server into the output folder.
"""

import base64
import csv
import io
import os
import urllib.request

API_URLS = [
    "http://www.vpngate.net/api/iphone",
    "https://download.vpngate.jp/api/iphone/",
]
OUTPUT_DIR = "ovpn"
TIMEOUT = 30


def fetch_list():
    last_error = None
    for url in API_URLS:
        try:
            request = urllib.request.Request(
                url, headers={"User-Agent": "VPNGate-Server/1.0"}
            )
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                raw = response.read()
            text = raw.decode("utf-8", errors="replace")
            if "*vpn_servers" in text:
                return text
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            continue
    raise RuntimeError(f"Could not fetch VPNGate list: {last_error}")


def parse_rows(text):
    lines = text.splitlines()
    # Drop the leading marker line ("*vpn_servers").
    if lines and lines[0].strip().lower() == "*vpn_servers":
        lines = lines[1:]
    # Drop trailing marker/empty lines.
    while lines and lines[-1].strip() in ("*", ""):
        lines.pop()
    csv_text = "\n".join(lines)
    reader = csv.DictReader(io.StringIO(csv_text))
    rows = []
    for row in reader:
        # Normalise header names: strip a leading "#" and surrounding spaces.
        normalised = {}
        for key, value in row.items():
            clean_key = (key or "").strip().lstrip("#").strip()
            normalised[clean_key] = value
        rows.append(normalised)
    return rows


def safe_name(value):
    return "".join(ch if ch.isalnum() or ch in "._-" else "_" for ch in value)


def main():
    print("Fetching server list from VPNGate ...")
    text = fetch_list()
    rows = parse_rows(text)
    print(f"Parsed {len(rows)} servers.")

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    saved = 0
    for index, row in enumerate(rows):
        host = (row.get("HostName") or "").strip()
        ip = (row.get("IP") or "").strip()
        encoded = (row.get("OpenVPN_ConfigData_Base64") or "").strip()
        if not encoded:
            continue
        try:
            decoded = base64.b64decode(encoded).decode("utf-8", errors="replace")
        except Exception:
            continue
        base = f"{host}_{ip}" if host and ip else f"server_{index}"
        filename = safe_name(base) + ".ovpn"
        path = os.path.join(OUTPUT_DIR, filename)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(decoded)
        saved += 1

    print(f"Collected {saved} .ovpn files into '{OUTPUT_DIR}/'.")


if __name__ == "__main__":
    main()
