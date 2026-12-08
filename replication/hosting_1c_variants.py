"""Step-8 variants for the failed 1c method check on the paper's own list
(Tranco 66W3X + OpenINTEL 2024-08-25). None of them reproduces the paper's Table 2 top-10K column.

Usage: python -I -m replication.hosting_1c_variants DATA_DIR OUT_TXT
"""
import collections
import os
import sys

import pyarrow
import pyarrow.compute as pc
import pyarrow.parquet as pq

from replication.common import load, path
from replication.provider_map import Mapper, PROVIDERS

DATA, OUT = sys.argv[1], sys.argv[2]
M = Mapper(os.path.join(DATA, 'wayback/ip2asn-v4.tsv.gz'))
top = load(path(DATA, 'T_2024'), 10000)
t = pq.read_table(os.path.join(DATA, 'openintel/tranco_2024-08-25.parquet'),
                  columns=['query_name', 'ip4_address'], filters=[('query_type', '=', 'A'), ('response_type', '=', 'A')])
names = set(d + '.' for d in top) | set('www.' + d + '.' for d in top)
t = t.filter(pc.is_in(t['query_name'], value_set=pyarrow.array(list(names))))
ips = collections.defaultdict(set)
for q, ip in zip(t['query_name'].to_pylist(), t['ip4_address'].to_pylist()):
    if ip:
        ips[q].add(ip)
LABS = [l for l, _, _ in PROVIDERS]
lines = ['paper (Table 2)                        Hostinger=1 Cloudflare=2 NameCheap=6 OVH=1 Hetzner=4 '
         'Interserver=0 Amazon=4 Contabo=0 20I=0 WHG=0 TOTAL~16']


def majority(s):
    return collections.Counter(M.provider(ip) or 'unmapped' for ip in s).most_common(1)[0][0]


def run(name, doms, key, mode, denom):
    cnt, res = collections.Counter(), 0
    for d in doms:
        s = ips.get(key(d))
        if not s:
            continue
        res += 1
        if mode == 'majority':
            cnt[majority(s)] += 1
        else:
            for lab in set(M.provider(ip) or 'unmapped' for ip in s):
                cnt[lab] += 1
    D = res if denom == 'resolved' else len(doms)
    lines.append(f'{name:38s} denom={D:6,} ' + ' '.join(f'{l.split()[0]}={100 * cnt[l] / D:.2f}' for l in LABS)
                 + f'  TOTAL={100 * sum(cnt[l] for l in LABS) / D:.2f}')


run('baseline apex, majority, /10K', top, lambda d: d + '.', 'majority', 'all')
run('V1 www name, majority, /10K', top, lambda d: 'www.' + d + '.', 'majority', 'all')
run('V2 apex, majority, /resolved', top, lambda d: d + '.', 'majority', 'resolved')
run('V3 apex, any-IP counting, /10K', top, lambda d: d + '.', 'any', 'all')
run('V4 apex else www, majority, /10K', top, lambda d: (d + '.') if (d + '.') in ips else ('www.' + d + '.'), 'majority', 'all')
run('V5 top 1K only, apex, majority', top[:1000], lambda d: d + '.', 'majority', 'all')
open(OUT, 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
