# VPNGate-Server

Collect `.ovpn` configuration files from the public VPNGate API.

## Usage

```bash
python3 collect_ovpn.py
```

The script fetches the VPNGate server list (CSV), decodes each server's
Base64-encoded OpenVPN configuration and writes one `.ovpn` file per server
into the `ovpn/` folder.

## Branches

- `main` — collects `.ovpn` files using the official VPNGate CSV API.
- `2n api` — collects the same `.ovpn` files using a mirrored JSON API.
