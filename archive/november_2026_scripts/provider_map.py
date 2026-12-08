"""IP -> Table-2 provider mapping via the public iptoasn.com table (offline lookup).
validate: python -I provider_map.py IP2ASN_TSV_GZ CRIMSON_DATA_JSON
"""
import sys, gzip, bisect, ipaddress, re, json, collections

PROVIDERS = [  # (paper label in Table 2, regex on iptoasn AS description, paper data.json isp value)
 ('Hostinger', r'hostinger', 'hostinger'), ('Cloudflare', r'cloudflare', 'cloudflare'),
 ('NameCheap', r'namecheap', 'namecheap'), ('OVH', r'\bovh', 'ovh'), ('Hetzner', r'hetzner', 'hetzner'),
 ('Interserver', r'interserver', 'interserver'), ('Amazon', r'\bamazon', 'amazon'),
 ('Contabo GmbH', r'contabo', 'contabo gmbh'), ('20I Limited', r'\b20i\b', '20i limited'),
 ('WHG', r'\bwhg\b', 'whg hosting services ltd'),
]
class Mapper:
    def __init__(self, path):
        self.starts, self.ends, self.desc, self.asn = [], [], [], []
        with gzip.open(path, 'rt', encoding='utf-8', errors='replace') as f:
            for line in f:
                a, b, asn, cc, desc = line.rstrip('\n').split('\t')
                self.starts.append(int(ipaddress.IPv4Address(a))); self.ends.append(int(ipaddress.IPv4Address(b)))
                self.asn.append(asn); self.desc.append(desc)
        self.rx = [(lab, re.compile(r, re.I)) for lab, r, _ in PROVIDERS]
    def lookup(self, ip):
        try: n = int(ipaddress.IPv4Address(ip))
        except Exception: return None, None
        i = bisect.bisect_right(self.starts, n) - 1
        if i >= 0 and self.starts[i] <= n <= self.ends[i]: return self.asn[i], self.desc[i]
        return None, None
    def provider(self, ip):
        asn, desc = self.lookup(ip)
        if desc is None: return None
        for lab, rx in self.rx:
            if rx.search(desc): return lab
        return 'other'

if __name__ == '__main__':
    M = Mapper(sys.argv[1]); data = json.load(open(sys.argv[2]))
    paper2lab = {p: lab for lab, _, p in PROVIDERS}
    tot = collections.Counter(); both = collections.Counter(); mine = collections.Counter(); n_ip = 0
    for r in data:
        pl = paper2lab.get((r.get('isp') or '').strip().lower(), 'other')
        tot[pl] += 1
        ip = r.get('query')
        if not ip: continue
        n_ip += 1; ml = M.provider(ip) or 'unmapped'
        mine[ml] += 1
        if ml == pl: both[pl] += 1
    print(f'scam records {len(data):,}; with IP {n_ip:,}')
    print('provider | paper count (Table 2 check) | mine | agree | recall | precision')
    for lab, _, _ in PROVIDERS:
        rc = both[lab]/tot[lab] if tot[lab] else 0; pr = both[lab]/mine[lab] if mine[lab] else 0
        print(f'{lab:13s} | {tot[lab]:6,} | {mine[lab]:6,} | {both[lab]:6,} | {rc:.3f} | {pr:.3f}')
    t10 = sum(tot[l] for l,_,_ in PROVIDERS); m10 = sum(mine[l] for l,_,_ in PROVIDERS); a10 = sum(both[l] for l,_,_ in PROVIDERS)
    print(f'TOTAL-10      | {t10:6,} | {m10:6,} | {a10:6,} | {a10/t10:.3f} | {a10/m10:.3f}   unmapped={mine["unmapped"]}')
