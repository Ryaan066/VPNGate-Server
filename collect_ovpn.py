#!/usr/bin/env python3
"""Collect .ovpn files from VPNGate (CSV official API or JSON mirror)."""

import argparse
import base64
import csv
import io
import json
import os
import random
import urllib.request

API_URLS = [
    "http://www.vpngate.net/api/iphone",
    "https://download.vpngate.jp/api/iphone/",
]
MIRROR_URLS = [
    "https://raw.githubusercontent.com/fdciabdul/Vpngate-Scraper-API/refs/heads/main/json/data.json",
    "https://raw.githubusercontent.com/bagussatoto/Vpngate-Scraper-API/refs/heads/main/json/data.json",
]
OUTPUT_DIR = "ovpn"
TIMEOUT = 45
RETRIES = 2


def fetch_list():
    last_error = None
    for _ in range(RETRIES):
        urls = list(API_URLS)
        random.shuffle(urls)
        for url in urls:
            try:
                request = urllib.request.Request(url, headers={"User-Agent": "VPNGate-Server/1.0"})
                with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                    raw = response.read()
                text = raw.decode("utf-8", errors="replace")
                if "*vpn_servers" in text:
                    return text
            except Exception as exc:
                last_error = exc
                continue
    raise RuntimeError(f"Could not fetch VPNGate list: {last_error}")


def fetch_mirror():
    last_error = None
    for _ in range(RETRIES):
        urls = list(MIRROR_URLS)
        random.shuffle(urls)
        for url in urls:
            try:
                request = urllib.request.Request(url, headers={"User-Agent": "VPNGate-Server/1.0"})
                with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                    raw = response.read()
                data = json.loads(raw.decode("utf-8"))
                if isinstance(data, list) and data:
                    return data, url
            except Exception as exc:
                last_error = exc
                continue
    raise RuntimeError(f"Could not fetch VPNGate mirror: {last_error}")


def parse_rows(text):
    lines = text.splitlines()
    if lines and lines[0].strip().lower() == "*vpn_servers":
        lines = lines[1:]
    while lines and lines[-1].strip() in ("*", ""):
        lines.pop()
    csv_text = "\n".join(lines)
    reader = csv.DictReader(io.StringIO(csv_text))
    rows = []
    for row in reader:
        normalised = {}
        for key, value in row.items():
            clean_key = (key or "").strip().lstrip("#").strip()
            normalised[clean_key] = value
        rows.append(normalised)
    return rows


def iter_servers(data):
    for item in data:
        if isinstance(item, dict) and isinstance(item.get("servers"), list):
            for server in item["servers"]:
                yield server
        elif isinstance(item, dict) and "openvpn_configdata_base64" in item:
            yield item


def load_list(input_path=None):
    if input_path:
        with open(input_path, "r", encoding="utf-8", errors="replace") as handle:
            return handle.read()
    return fetch_list()


def safe_name(value):
    return "".join(ch if ch.isalnum() or ch in "._-" else "_" for ch in value)


def collect_csv(rows, output_dir):
    os.makedirs(output_dir, exist_ok=True)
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
        path = os.path.join(output_dir, filename)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(decoded)
        saved += 1
    return saved


def collect_json(data, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    saved = 0
    index = 0
    for server in iter_servers(data):
        host = str(server.get("hostname") or server.get("HostName") or "").strip()
        ip = str(server.get("ip") or server.get("IP") or "").strip()
        encoded = str(
            server.get("openvpn_configdata_base64")
            or server.get("OpenVPN_ConfigData_Base64")
            or ""
        ).strip()
        if not encoded:
            continue
        try:
            decoded = base64.b64decode(encoded).decode("utf-8", errors="replace")
        except Exception:
            continue
        base = f"{host}_{ip}" if host and ip else f"server_{index}"
        filename = safe_name(base) + ".ovpn"
        path = os.path.join(output_dir, filename)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(decoded)
        saved += 1
        index += 1
    return saved


def main():
    parser = argparse.ArgumentParser(description="Collect .ovpn files from VPNGate.")
    parser.add_argument("--source", choices=["csv", "json", "auto"], default="auto",
                        help="Data source: official CSV API, JSON mirror, or auto.")
    parser.add_argument("--input", help="Path to a pre-fetched VPNGate file (CSV or JSON).")
    parser.add_argument("--output", default=OUTPUT_DIR, help="Output directory.")
    args = parser.parse_args()

    if args.input:
        with open(args.input, "r", encoding="utf-8", errors="replace") as handle:
            raw = handle.read()
        stripped = raw.lstrip()
        if stripped.startswith("[") or stripped.startswith("{"):
            try:
                data = json.loads(raw)
                saved = collect_json(data, args.output)
                print(f"Collected {saved} .ovpn files into '{args.output}/'.")
                return
            except json.JSONDecodeError:
                pass
        rows = parse_rows(raw)
        print(f"Parsed {len(rows)} servers.")
        saved = collect_csv(rows, args.output)
        print(f"Collected {saved} .ovpn files into '{args.output}/'.")
        return

    if args.source == "json":
        print("Fetching VPNGate server list from mirror ...")
        data, url = fetch_mirror()
        print(f"Source: {url}")
        saved = collect_json(data, args.output)
        print(f"Collected {saved} .ovpn files into '{args.output}/'.")
        return

    print("Fetching server list from VPNGate ...")
    text = fetch_list()
    rows = parse_rows(text)
    print(f"Parsed {len(rows)} servers.")
    saved = collect_csv(rows, args.output)
    print(f"Collected {saved} .ovpn files into '{args.output}/'.")


if __name__ == "__main__":
    main()
