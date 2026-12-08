import sys, collections
sys.path.insert(0, sys.argv[1]); from common import load
def tlds(doms): return collections.Counter(d.rsplit('.',1)[-1] for d in doms)
def report(name, path, prev_path=None):
    full = load(path); n = len(full); dup = n - len(set(full))
    t = tlds(full); top10 = t.most_common(10); s10 = sum(v for _,v in top10)
    k = full[:10000]; tk = tlds(k)
    print(f'## {name}: rows={n} duplicates={dup}')
    print(f'  [TR-1] .com in full list      : {t["com"]}/{n} = {100*t["com"]/n:.2f}%')
    print(f'  [TR-2] top-10 TLDs in full list: {s10}/{n} = {100*s10/n:.2f}%  {[x for x,_ in top10]}')
    print(f'  [BA-1] .com in top 10K        : {tk["com"]}/{len(k)} = {100*tk["com"]/len(k):.2f}%   (net={tk["net"]}, org={tk["org"]}, online={tk["online"]}, ltd={tk["ltd"]})')
    if prev_path:
        prev = set(load(prev_path)); new = sum(1 for d in full if d not in prev)
        print(f'  [TR-3] daily change vs {prev_path}: {new}/{n} = {100*new/n:.3f}% not in previous day')
args = sys.argv[2:]
for a in args:
    parts = a.split('=',1)[1].split('|')
    report(a.split('=',1)[0], parts[0], parts[1] if len(parts)>1 else None)
