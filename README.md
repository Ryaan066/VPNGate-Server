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

Deduplicate by IP:

```bash
python3 dedup_ovpn.py --input ovpn
```

Output goes to `ovpn/` by default. Use `--output` to change it.
