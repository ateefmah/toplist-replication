"""Diff a re-run against the results recorded in November 2026.

Usage: python -I verify/compare_results.py RECORDED.json RERUN.json
Each key: SAME, CHANGED (both values shown), SKIPPED in re-run (an input was missing), or NEW.
Exit code 1 if anything CHANGED.
"""
import json
import sys

old, new = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
changed = 0
for k in sorted(set(old) | set(new)):
    a, b = old.get(k), new.get(k)
    if isinstance(b, str) and b.startswith('SKIPPED'):
        print(f'SKIPPED   {k}: {b}')
    elif a is None:
        print(f'NEW       {k}: {b}')
    elif a == b:
        print(f'SAME      {k}')
    else:
        changed += 1
        print(f'CHANGED   {k}\n    recorded: {a}\n    re-run:   {b}')
print(f'{changed} changed')
sys.exit(1 if changed else 0)
