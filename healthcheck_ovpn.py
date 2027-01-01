#!/usr/bin/env python3
"""Health-check VPNGate .ovpn files by attempting an OpenVPN TLS handshake."""
import argparse, os, subprocess, time, glob, shutil

def assigned_files(input_dir, chunk, total):
    files = sorted(glob.glob(os.path.join(input_dir, '*.ovpn')))
    return [f for i, f in enumerate(files) if i % total == chunk]

def run_health(path):
    log = path + '.health.log'
    pidfile = '/tmp/hc.pid'
    try:
        with open(log, 'w') as f:
            p = subprocess.Popen(
                ['sudo', 'timeout', '45', 'openvpn', '--config', path,
                 '--verb', '3', '--connect-timeout', '10', '--tls-timeout', '10',
                 '--dev', 'null', '--auth-nocache', '--writepid', pidfile],
                stdout=f, stderr=subprocess.STDOUT)
        for _ in range(40):
            time.sleep(1)
            try:
                txt = open(log).read()
            except OSError:
                txt = ''
            if 'Initialization Sequence Completed' in txt or 'Peer Connection Initiated' in txt:
                break
            if p.poll() is not None:
                break
        try:
            txt = open(log).read()
        except OSError:
            txt = ''
        ok = ('Initialization Sequence Completed' in txt) or ('Peer Connection Initiated' in txt)
        try:
            pid = int(open(pidfile).read().strip())
            subprocess.run(['sudo', 'kill', str(pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass
        subprocess.run(['sudo', 'pkill', '-f', 'openvpn --config ' + path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            p.wait(timeout=10)
        except Exception:
            try:
                p.kill()
            except Exception:
                pass
        return ok
    finally:
        for fp in (log, pidfile):
            try:
                os.remove(fp)
            except OSError:
                pass

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', required=True)
    ap.add_argument('--output', required=True)
    ap.add_argument('--chunk', type=int, default=0)
    ap.add_argument('--total', type=int, default=20)
    args = ap.parse_args()
    os.makedirs(args.output, exist_ok=True)
    files = assigned_files(args.input, args.chunk, args.total)
    passed = []
    for f in files:
        name = os.path.basename(f)
        ok = run_health(f)
        print(f'{"PASS" if ok else "FAIL"} {name}', flush=True)
        if ok:
            passed.append(name)
            shutil.copy2(f, os.path.join(args.output, name))
    with open(os.path.join(args.output, 'passed.txt'), 'w') as fh:
        for n in passed:
            fh.write(n + '\n')
    print(f'Chunk {args.chunk}: {len(passed)}/{len(files)} passed', flush=True)

if __name__ == '__main__':
    main()
