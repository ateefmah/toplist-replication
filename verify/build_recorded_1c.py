"""One-off provenance script: assembles results/recorded_2026-11/results_hosting_1c.json from the
1c outputs logged in November 2026 (results/recorded_2026-11/1c_logs/*.txt and the last JSON dump).

Why it exists: the November script overwrote its JSON on every run, so only the last run (Umbrella
2024) survived as JSON; the other runs survived as printed tables. One table, Tranco 66W3X +
OpenINTEL 2024-08-25, was only printed to the session log; its counts are entered below exactly as
logged (session transcript, 2026-11-16 ~03:33 UTC).

Usage: python verify/build_recorded_1c.py RECORDED_DIR
"""
import glob
import json
import os
import re
import sys

D = sys.argv[1]
LABS = ['Hostinger', 'Cloudflare', 'NameCheap', 'OVH', 'Hetzner', 'Interserver', 'Amazon', 'Contabo GmbH', '20I Limited', 'WHG']
out = {}
for f in sorted(glob.glob(os.path.join(D, '1c_logs', '*.txt'))):
    cur = None
    for line in open(f):
        m = re.match(r'## (\S+) .*resolved\(A in OpenINTEL\)=([\d,]+)/10,000', line)
        if m:
            cur = m.group(1)
            out[cur] = {'resolved': int(m.group(2).replace(',', '')), 'iptoasn': {}, 'oi_as_full': {}}
            continue
        m = re.match(r'\s+(.+?)\s+\d+% \|\s+([\d,]+) \(.*?\) \|\s+([\d,]+) \(', line)
        if cur and m and m.group(1).strip() in LABS:
            out[cur]['iptoasn'][m.group(1).strip()] = int(m.group(2).replace(',', ''))
            out[cur]['oi_as_full'][m.group(1).strip()] = int(m.group(3).replace(',', ''))
last = json.load(open(os.path.join(D, '1c_logs', 'last_run_U2024.json')))
for k, v in last.items():
    out[k] = {'resolved': v['resolved'], 'iptoasn': {l: v['iptoasn'].get(l, 0) for l in LABS},
              'oi_as_full': {l: v['oi_as_full'].get(l, 0) for l in LABS}}
# Tranco 66W3X + OpenINTEL 2024-08-25, as logged (measurement-time-ASN column from the corrected re-run)
ipt = [2, 2143, 3, 90, 101, 1, 1715, 0, 0, 1]
oia = [4, 2175, 3, 90, 101, 1, 1741, 0, 0, 0]
out['T_2024'] = {'resolved': 8566, 'iptoasn': dict(zip(LABS, ipt)), 'oi_as_full': dict(zip(LABS, oia))}
for k, v in out.items():
    assert set(v['iptoasn']) == set(LABS), (k, v)
json.dump(dict(sorted(out.items())), open(os.path.join(D, 'results_hosting_1c.json'), 'w'), indent=1)
print({k: sum(v['iptoasn'].values()) for k, v in sorted(out.items())})
