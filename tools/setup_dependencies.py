"""Reconstruct the pinned official frameworks and apply the REP patches."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]

def run(args, cwd=None):
    subprocess.run([str(a) for a in args], cwd=cwd, check=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--skip-install', action='store_true', help='Prepare source checkouts without pip installation')
    args = parser.parse_args()
    lock = json.loads((ROOT / 'upstream.lock.json').read_text(encoding='utf-8'))
    for name, entry in lock.items():
        checkout = ROOT / '_deps' / name
        checkout.parent.mkdir(exist_ok=True)
        if not checkout.exists():
            run(['git', '-c', 'core.autocrlf=false', 'clone', entry['url'], checkout])
            run(['git', 'checkout', '--detach', entry['commit']], checkout)
        actual = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=checkout, text=True).strip()
        if actual != entry['commit']:
            raise RuntimeError('Unexpected upstream commit in ' + str(checkout))
        patch = ROOT / entry['patch']
        check = subprocess.run(['git', 'apply', '--check', str(patch)], cwd=checkout, capture_output=True)
        if check.returncode == 0:
            run(['git', 'apply', str(patch)], checkout)
        else:
            reverse = subprocess.run(['git', 'apply', '--reverse', '--check', str(patch)], cwd=checkout, capture_output=True)
            if reverse.returncode != 0:
                raise RuntimeError('Checkout has incompatible local changes: ' + check.stderr.decode(errors='replace'))
            print(name + ': patch already applied')
    if not args.skip_install:
        for name in ('rsl_rl', 'legged_gym'):
            run([sys.executable, '-m', 'pip', 'install', '--no-deps', '-e', ROOT / '_deps' / name])
    print('REP official dependencies are prepared at ' + str(ROOT / '_deps'))

if __name__ == '__main__':
    main()
