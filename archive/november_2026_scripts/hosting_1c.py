"""Claim 1c (Babylon Table 2 'Perc. in Top 10k') from third-party DNS data. Offline: no resolution by us.
For each list's top 10K: A records published by OpenINTEL for the apex name (query_type=A, response_type=A),
IP -> provider via iptoasn (primary, validated against the paper's own ISP labels) and via OpenINTEL's
own measurement-time 'as_full' (sensitivity). Per domain: provider of the majority of its A IPs, ties -> smallest IP.
Usage: python -I hosting_1c.py SCRIPTS_DIR LISTS_DIR WB_DIR OI_DIR IP2ASN  PAIRS...   (PAIR = label=listpath=oi_tag)
"""
import sys, os, collections, ipaddress, re, json
sys.path.insert(0, sys.argv[1])
from common import load
from provider_map import Mapper, PROVIDERS
import pyarrow.parquet as pq, pyarrow.compute as pc

OI, M = sys.argv[4], Mapper(sys.argv[5])
RX = [(lab, re.compile(r, re.I)) for lab, r, _ in PROVIDERS]
ASN_DESC = dict(zip(M.asn, M.desc))  # ASN -> AS name, from the same iptoasn table
def lab_from_desc(as_full):
    # OpenINTEL's measurement-time origin AS, e.g. '[13335]'; first ASN, named via iptoasn
    m = re.search(r'\d+', as_full or '')
    desc = ASN_DESC.get(m.group(0)) if m else None
    if not desc: return None
    for lab, rx in RX:
        if rx.search(desc): return lab
    return 'other'
PAPER = {'Hostinger':1,'Cloudflare':2,'NameCheap':6,'OVH':1,'Hetzner':4,'Interserver':0,'Amazon':4,'Contabo GmbH':0,'20I Limited':0,'WHG':0}
out = {}
for pair in sys.argv[6:]:
    label, lpath, tag = pair.split('=')
    top = load(lpath, 10000); want = set(d + '.' for d in top)
    t = pq.read_table(os.path.join(OI, tag + '.parquet'), columns=['query_name','query_type','response_type','ip4_address','as_full'],
                      filters=[('query_type','=','A'), ('response_type','=','A')])
    t = t.filter(pc.is_in(t['query_name'], value_set=__import__('pyarrow').array(list(want))))
    ips = collections.defaultdict(dict)
    for q, ip, asf in zip(t['query_name'].to_pylist(), t['ip4_address'].to_pylist(), t['as_full'].to_pylist()):
        if ip: ips[q][ip] = asf
    res = {}
    for which in ('iptoasn', 'oi_as_full'):
        cnt = collections.Counter()
        for q, d in ips.items():
            labs = collections.Counter(); first = {}
            for ip in sorted(d, key=lambda x: int(ipaddress.IPv4Address(x))):
                l = M.provider(ip) if which == 'iptoasn' else lab_from_desc(d[ip])
                l = l or 'unmapped'; labs[l] += 1; first.setdefault(l, ip)
            best = max(labs.items(), key=lambda kv: (kv[1], -int(ipaddress.IPv4Address(first[kv[0]]))))[0]
            cnt[best] += 1
        res[which] = cnt
    n_res = len(ips)
    print(f'## {label}  list={os.path.basename(os.path.dirname(lpath)) or ""}{os.path.basename(lpath)}  oi={tag}  resolved(A in OpenINTEL)={n_res:,}/10,000')
    print('   provider        paper | iptoasn n (%/10K) | OI as_full n (%/10K)')
    for lab, _, _ in PROVIDERS:
        a = res['iptoasn'][lab]; b = res['oi_as_full'][lab]
        print(f'   {lab:14s} {PAPER[lab]:>3}% | {a:5,} ({100*a/10000:5.2f}%) | {b:5,} ({100*b/10000:5.2f}%)')
    ta = sum(res['iptoasn'][l] for l,_,_ in PROVIDERS); tb = sum(res['oi_as_full'][l] for l,_,_ in PROVIDERS)
    print(f'   {"TOTAL-10":14s} ~16% | {ta:5,} ({100*ta/10000:5.2f}%) | {tb:5,} ({100*tb/10000:5.2f}%)')
    out[label] = {'resolved': n_res, 'iptoasn': dict(res['iptoasn']), 'oi_as_full': dict(res['oi_as_full'])}
json.dump(out, open(os.path.join(sys.argv[1], 'results_1c.json'), 'w'), indent=1)
