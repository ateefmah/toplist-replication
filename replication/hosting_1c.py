"""Claim 1c (Babylon Table 2, 'Perc. in Top 10k') from OpenINTEL's published DNS measurements.

No resolution is done here: A records come from OpenINTEL's open top-list data for each list's
top 10K (apex name, query_type=A, response_type=A). Each IP is mapped to its origin AS with
iptoasn (primary; validated against the paper's own ISP labels by provider_map.py) and, as a
sensitivity check, via OpenINTEL's measurement-time ASN named through the same iptoasn table.
Per domain: the provider of the majority of its A IPs, ties -> smallest IP. Denominator 10,000.

Usage: python -I -m replication.hosting_1c DATA_DIR OUT_JSON
"""
import collections
import ipaddress
import json
import os
import re
import sys

import pyarrow
import pyarrow.compute as pc
import pyarrow.parquet as pq

from replication.common import load, path, have
from replication.provider_map import Mapper, PROVIDERS

DATA, OUT = sys.argv[1], sys.argv[2]
PAIRS = [  # (result label, list key, OpenINTEL day tag)
    ('T_2024', 'T_2024', 'tranco_2024-08-25'), ('T_churn', 'T_churn', 'tranco_2026-10-16'),
    ('T_frozen', 'T_frozen', 'tranco_2026-11-14'), ('U_2024a', 'U_2024a', 'umbrella_2024-07-29'),
    ('U_2024b', 'U_2024b', 'umbrella_2024-09-20'), ('U_churn', 'U_churn', 'umbrella_2026-10-22'),
    ('U_frozen', 'U_frozen', 'umbrella_2026-11-15'), ('M_churn', 'M_churn', 'majestic_2026-10-20'),
    ('M_frozen', 'M_frozen', 'majestic_2026-11-15'),
]
PAPER = {'Hostinger': 1, 'Cloudflare': 2, 'NameCheap': 6, 'OVH': 1, 'Hetzner': 4, 'Interserver': 0,
         'Amazon': 4, 'Contabo GmbH': 0, '20I Limited': 0, 'WHG': 0}

M = Mapper(os.path.join(DATA, 'wayback/ip2asn-v4.tsv.gz'))
RX = [(lab, re.compile(r, re.I)) for lab, r, _ in PROVIDERS]
ASN_DESC = dict(zip(M.asn, M.desc))


def lab_from_asfull(as_full):
    m = re.search(r'\d+', as_full or '')
    desc = ASN_DESC.get(m.group(0)) if m else None
    if not desc:
        return None
    for lab, rx in RX:
        if rx.search(desc):
            return lab
    return 'other'


def ipkey(ip):
    return int(ipaddress.IPv4Address(ip))


out = {}
for label, key, tag in PAIRS:
    oi = os.path.join(DATA, 'openintel', tag + '.parquet')
    if not have(DATA, key) or not os.path.exists(oi):
        print(f'## {label}: SKIPPED (list present={have(DATA, key)}, OpenINTEL present={os.path.exists(oi)})')
        out[label] = 'SKIPPED: missing input'
        continue
    want = set(d + '.' for d in load(path(DATA, key), 10000))
    t = pq.read_table(oi, columns=['query_name', 'ip4_address', 'as_full'],
                      filters=[('query_type', '=', 'A'), ('response_type', '=', 'A')])
    t = t.filter(pc.is_in(t['query_name'], value_set=pyarrow.array(list(want))))
    ips = collections.defaultdict(dict)
    for q, ip, asf in zip(t['query_name'].to_pylist(), t['ip4_address'].to_pylist(), t['as_full'].to_pylist()):
        if ip:
            ips[q][ip] = asf
    res = {}
    for which in ('iptoasn', 'oi_as_full'):
        cnt = collections.Counter()
        for q, d in ips.items():
            labs, first = collections.Counter(), {}
            for ip in sorted(d, key=ipkey):
                lab = (M.provider(ip) if which == 'iptoasn' else lab_from_asfull(d[ip])) or 'unmapped'
                labs[lab] += 1
                first.setdefault(lab, ip)
            best = max(labs.items(), key=lambda kv: (kv[1], -ipkey(first[kv[0]])))[0]
            cnt[best] += 1
        res[which] = cnt
    print(f'## {label}  oi={tag}  domains with an A record in OpenINTEL={len(ips):,}/10,000')
    print('   provider        paper | iptoasn n (%/10K) | OpenINTEL ASN n (%/10K)')
    for lab, _, _ in PROVIDERS:
        a, b = res['iptoasn'][lab], res['oi_as_full'][lab]
        print(f'   {lab:14s} {PAPER[lab]:>3}% | {a:5,} ({a / 100:5.2f}%) | {b:5,} ({b / 100:5.2f}%)')
    ta = sum(res['iptoasn'][l] for l, _, _ in PROVIDERS)
    tb = sum(res['oi_as_full'][l] for l, _, _ in PROVIDERS)
    print(f'   {"TOTAL-10":14s} ~16% | {ta:5,} ({ta / 100:5.2f}%) | {tb:5,} ({tb / 100:5.2f}%)', flush=True)
    out[label] = {'resolved': len(ips),
                  'iptoasn': {l: res['iptoasn'][l] for l, _, _ in PROVIDERS},
                  'oi_as_full': {l: res['oi_as_full'][l] for l, _, _ in PROVIDERS}}
json.dump(out, open(OUT, 'w'), indent=1)
