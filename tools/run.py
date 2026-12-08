"""Run a REP entry point with the prepared dependencies first on sys.path."""
import argparse
import os
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parents[1]
ENTRIES = {'rep-train': 'train_joint_rep.py', 'calibrate': 'calibrate_joint_rep_score.py',
           'train': 'train.py'}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('entry', choices=ENTRIES)
    args, remaining = parser.parse_known_args()
    scripts = ROOT / '_deps' / 'legged_gym' / 'legged_gym' / 'scripts'
    script = scripts / ENTRIES[args.entry]
    if not script.is_file():
        parser.error('Download the official dependencies into _deps and apply the REP patches as described in README.md')
    os.environ['REP_ROOT'] = str(ROOT)
    sys.path[:0] = [str(scripts), str(ROOT / '_deps' / 'legged_gym'), str(ROOT / '_deps' / 'rsl_rl')]
    sys.argv = [str(script)] + remaining
    runpy.run_path(str(script), run_name='__main__')

if __name__ == '__main__':
    main()
