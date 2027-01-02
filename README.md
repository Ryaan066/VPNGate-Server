# ServerSource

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

- `Server-System` (default) — collector scripts and workflows.
- `configs/ovpn` — published, health-checked and tunnel-tested `.ovpn` files.

## Pipeline

The `VPNGate OVPN Pipeline` workflow on `Server-System` runs every 10 minutes
(with a 0-5 minute random delay). It collects `.ovpn` files with every method,
removes duplicates by IP, runs health checks, runs tunnel tests, and publishes
only the verified files to `configs/ovpn`.

The `Server-System` branch also has six single-method collector workflows:

- `collect-ovpn-main.yml` — official VPNGate CSV API on Ubuntu.
- `collect-ovpn-2n.yml` — JSON mirror API on Ubuntu.
- `collect-ovpn-3rd.yml` — official CSV API on Ubuntu.
- `collect-ovpn-4th.yml` — official CSV API on Ubuntu.
- `collect-ovpn-5th.yml` — official CSV API on arm64 Ubuntu.
- `collect-ovpn-6th.yml` — CSV fetched by curl, then parsed, on arm64 Ubuntu.

These six workflows upload artifacts only. They do not publish to `configs/ovpn`.
