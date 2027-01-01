#!/usr/bin/env python3
"""Remove duplicate VPNGate servers by IP, keeping one .ovpn per IP."""

import argparse
import os
import shutil

def ip_from_name(name):
    base = name[:-5] if name.lower().endswith(".ovpn") else name
    if "_" in base:
        return base.rsplit("_", 1)[-1]
    return base


def main():
    parser = argparse.ArgumentParser(description="Deduplicate .ovpn files by IP.")
    parser.add_argument("--input", default="ovpn", help="Input directory with .ovpn files.")
    parser.add_argument("--output", default=None, help="Output directory (default: in-place).")
    args = parser.parse_args()

    src = args.input
    files = sorted(f for f in os.listdir(src) if f.lower().endswith(".ovpn"))
    seen = {}
    kept = []
    removed = []
    for name in files:
        ip = ip_from_name(name)
        if ip in seen:
            removed.append(name)
        else:
            seen[ip] = name
            kept.append(name)

    if args.output:
        os.makedirs(args.output, exist_ok=True)
        for name in kept:
            shutil.copy2(os.path.join(src, name), os.path.join(args.output, name))
        print(f"Kept {len(kept)}, removed {len(removed)} duplicates (unique IPs: {len(seen)}).")
        print(f"Output: {args.output}/")
    else:
        for name in removed:
            os.remove(os.path.join(src, name))
        print(f"Kept {len(kept)}, removed {len(removed)} duplicates (unique IPs: {len(seen)}).")


if __name__ == "__main__":
    main()
