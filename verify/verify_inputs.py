"""Compare every input in $DATA with the SHA-256 recorded when the analysis was run (config/expected_sha256.tsv).

Usage: python -I verify/verify_inputs.py DATA_DIR
Prints one line per expected file: MATCH, DIFFERENT, or MISSING. Exit code 1 if any file is DIFFERENT.
"""
import csv
import hashlib
import os
import sys

DATA = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WHERE = {'lists': ['tranco_'], 'wayback': ['umb_', 'maj_', 'ip2asn'], 'openintel': ['.parquet']}


def locate(name):
    for sub in ('lists', 'wayback', 'openintel', 'aux'):
        p = os.path.join(DATA, sub, name)
        if os.path.exists(p):
            return p
    return None


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


bad = 0
counts = {'MATCH': 0, 'DIFFERENT': 0, 'MISSING': 0}
for r in csv.DictReader(open(os.path.join(ROOT, 'config/expected_sha256.tsv')), delimiter='\t'):
    p = locate(r['file'])
    if not p:
        status = 'MISSING'
    else:
        status = 'MATCH' if sha256(p) == r['sha256'] else 'DIFFERENT'
    counts[status] += 1
    bad += status == 'DIFFERENT'
    print(f"{status:9s} {r['file']:40s} {r['note']}")
print(counts)
sys.exit(1 if bad else 0)
