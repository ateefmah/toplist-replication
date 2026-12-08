"""Step-8 variants for the failed 1c method check on the paper's own list (Tranco 66W3X + OpenINTEL 2024-08-25)."""
import sys, collections, ipaddress
sys.path.insert(0, sys.argv[1]); from common import load; from provider_map import Mapper, PROVIDERS
import pyarrow, pyarrow.parquet as pq, pyarrow.compute as pc
M = Mapper(sys.argv[3]); top = load(sys.argv[2], 10000)
t = pq.read_table(sys.argv[4], columns=['query_name','query_type','response_type','ip4_address'], filters=[('query_type','=','A'),('response_type','=','A')])
names = set(d+'.' for d in top) | set('www.'+d+'.' for d in top)
t = t.filter(pc.is_in(t['query_name'], value_set=pyarrow.array(list(names))))
ips = collections.defaultdict(set)
for q, ip in zip(t['query_name'].to_pylist(), t['ip4_address'].to_pylist()):
    if ip: ips[q].add(ip)
LABS = [l for l,_,_ in PROVIDERS]
def majority(s):
    c = collections.Counter(M.provider(ip) or 'unmapped' for ip in s); return c.most_common(1)[0][0]
def run(name, doms, key, mode, denom):
    cnt = collections.Counter(); res = 0
    for d in doms:
        s = ips.get(key(d))
        if not s: continue
        res += 1
        if mode == 'majority': cnt[majority(s)] += 1
        else:
            for l in set(M.provider(ip) or 'unmapped' for ip in s): cnt[l] += 1
        D = res if denom == 'resolved' else len(doms)
    D = res if denom == 'resolved' else len(doms)
    print(f'{name:38s} denom={D:6,} ' + ' '.join(f'{l.split()[0]}={100*cnt[l]/D:.2f}' for l in LABS) + f'  TOTAL={100*sum(cnt[l] for l in LABS)/D:.2f}')
print('paper (Table 2)                        Hostinger=1 Cloudflare=2 NameCheap=6 OVH=1 Hetzner=4 Interserver=0 Amazon=4 Contabo=0 20I=0 WHG=0 TOTAL~16')
run('baseline apex, majority, /10K', top, lambda d: d+'.', 'majority', 'all')
run('V1 www name, majority, /10K', top, lambda d: 'www.'+d+'.', 'majority', 'all')
run('V2 apex, majority, /resolved', top, lambda d: d+'.', 'majority', 'resolved')
run('V3 apex, any-IP counting, /10K', top, lambda d: d+'.', 'any', 'all')
run('V4 apex else www, majority, /10K', top, lambda d: (d+'.') if (d+'.') in ips else ('www.'+d+'.'), 'majority', 'all')
run('V5 top 1K only, apex, majority', top[:1000], lambda d: d+'.', 'majority', 'all')
