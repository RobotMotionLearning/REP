"""Run an entry while rejecting reads/imports from an excluded source tree.

Usage: python tools/audit_runtime.py --exclude-root /path/to/original --report outputs/audit.json train ...
"""
import argparse
import atexit
import json
from pathlib import Path
import runpy
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--exclude-root', required=True)
parser.add_argument('--report', type=Path, required=True)
args, remaining = parser.parse_known_args()
excluded = str(Path(args.exclude_root).resolve())
violations = []

def hook(event, values):
    if event == 'open' and values and isinstance(values[0], str):
        path = str(Path(values[0]).resolve())
        if path == excluded or path.startswith(excluded + '/'):
            violations.append(path)
            raise RuntimeError('Access to excluded source tree: ' + path)

def report():
    imports = {name: str(getattr(module, '__file__', '')) for name, module in sys.modules.items()
               if name.startswith(('isaacgym', 'legged_gym', 'rsl_rl'))}
    assert not any(path == excluded or path.startswith(excluded + '/') for path in imports.values()), imports
    args.report.parent.mkdir(parents=True, exist_ok=True)
    # Only release-relative code identities are recorded; do not publish a
    # user's excluded source-tree path or unrelated Python package paths.
    clean = {}
    for name, path in imports.items():
        clean[name] = path[path.index('/_deps/') + 1:] if '/_deps/' in path else 'external-sdk/' + name.replace('.', '/')
    args.report.write_text(json.dumps({'source_access_violations': len(violations),
                                      'loaded_project_modules': clean}, indent=2)+'\n', encoding='utf-8')

sys.addaudithook(hook)
atexit.register(report)
sys.argv = [str(Path(__file__).with_name('run.py'))] + remaining
runpy.run_path(str(Path(__file__).with_name('run.py')), run_name='__main__')
