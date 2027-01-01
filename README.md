# VPNGate-Server

Collect `.ovpn` configuration files from VPNGate.

## Usage

CSV (official VPNGate API, fetched by Python):

```bash
python3 collect_ovpn.py
```

JSON mirror API:

```bash
python3 collect_ovpn.py --source json
```

CSV fetched first by the operating system (curl), then parsed:

```bash
curl -fsSL -o vpngate.csv "http://www.vpngate.net/api/iphone"
python3 collect_ovpn.py --input vpngate.csv
```

Output goes to `ovpn/` by default. Use `--output` to change it.

## Branches

This branch (`unified`) keeps every collection method in one place. Each method
has its own workflow file under `.github/workflows/` so they do not conflict:

- `main` — official VPNGate CSV API on a GitHub-hosted Ubuntu runner.
- `2n-api` — JSON mirror API on a GitHub-hosted Ubuntu runner.
- `3rd-api` — official CSV API on a GitHub-hosted Ubuntu runner.
- `4th-api` — official CSV API on a GitHub-hosted Ubuntu runner.
- `5th-api` — official CSV API on a GitHub-hosted Linux (arm64) runner.
- `6th-api` — official CSV API requested through the runner OS (curl) on a
  GitHub-hosted Linux (arm64) runner.
