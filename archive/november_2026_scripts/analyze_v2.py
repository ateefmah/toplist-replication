"""Replication analysis v2. Offline only: reads list files, never contacts any listed domain.
Usage: python -I analyze_v2.py SCRIPTS_DIR LISTS_DIR WB_DIR CRIMSON_JSON  > results_v2.txt
"""
import sys, os, csv, json, collections
sys.path.insert(0, sys.argv[1])
from common import load
import wordninja, tldextract

L, W, CRIM = sys.argv[2], sys.argv[3], sys.argv[4]
P = lambda *a: os.path.join(*a)
EXT_ICANN = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None, include_psl_private_domains=False)
EXT_PRIV = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None, include_psl_private_domains=True)

# label -> (path, effective list date, how the date was established)
LISTS = {
 'T_frozen':  (P(L,'tranco_d/top-1m.csv'), '2026-11-15', 'Tranco ID JZWZY'),
 'U_frozen':  (P(L,'umbrella_d/top-1m.csv'), '2026-11-16', 'zip inner mtime 2026-11-16 01:08'),
 'M_frozen':  (P(L,'majestic.csv'), '2026-11-15', 'HTTP Last-Modified 2026-11-15 06:00:24 GMT'),
 'T_churn':   (P(L,'tranco_64VVX.csv'), '2026-10-16', 'Tranco ID 64VVX'),
 'U_churn':   (P(W,'umb_20261022105246/top-1m.csv'), '2026-10-22', 'Wayback 20261022105246; inner mtime 10-22 01:30'),
 'M_churn':   (P(W,'maj_20261020160743.csv'), '2026-10-20', 'Wayback 20261020160743 (after 06:00 update)'),
 'T_2024':    (P(L,'tranco_66W3X.csv'), '2024-08-25', 'Tranco ID 66W3X'),
 'T_2024m1':  (P(L,'tranco_V9K5N.csv'), '2024-08-24', 'Tranco ID V9K5N'),
 'T_2024p1':  (P(L,'tranco_93VP2.csv'), '2024-08-26', 'Tranco ID 93VP2'),
 'U_2024a':   (P(W,'umb_20240729194119/top-1m.csv'), '2024-07-29', 'Wayback 20240729194119; inner mtime 07-29'),
 'U_2024b':   (P(W,'umb_20240921000859/top-1m.csv'), '2024-09-20', 'Wayback 20240921000859; inner mtime 09-20'),
 'M_2024':    (P(W,'maj_20240921000929.csv'), '2024-09-20', 'Wayback 20240921000929 (before 06:00 update)'),
 'T_2019':    (P(L,'tranco_RNVW.csv'), '2019-02-18', 'Tranco ID RNVW (earliest archived list)'),
 'T_2019b':   (P(L,'tranco_RJYY.csv'), '2019-02-19', 'Tranco ID RJYY'),
 'U_2018':    (P(W,'umb_20180514010002/top-1m.csv'), '2018-05-13', 'Wayback 20180514010002; inner mtime 05-13'),
 'M_2018':    (P(W,'maj_20180512000013.csv'), '2018-05-11', 'Wayback 20180512000013 (Prev cols = 05-10 capture)'),
 'M_2018a':   (P(W,'maj_20180509000009.csv'), '2018-05-08', 'Wayback 20180509000009'),
 'M_2018b':   (P(W,'maj_20180510000012.csv'), '2018-05-09', 'Wayback 20180510000012'),
 'U_d180110': (P(W,'umb_dated_2018-01-10/top-1m.csv'), '2018-01-10', 'Cisco dated file via Wayback'),
 'U_d180111': (P(W,'umb_dated_2018-01-11/top-1m.csv'), '2018-01-11', 'Cisco dated file via Wayback'),
 'U_251231':  (P(W,'umb_20251231081148/top-1m.csv'), '2025-12-31', 'Wayback; inner mtime 12-31'),
 'U_260101':  (P(W,'umb_20260101232914/top-1m.csv'), '2026-01-01', 'Wayback; inner mtime 01-01'),
 'U_250311':  (P(W,'umb_20250311233838/top-1m.csv'), '2025-03-11', 'Wayback; inner mtime 03-11'),
 'U_250312':  (P(W,'umb_20250312183128/top-1m.csv'), '2025-03-12', 'Wayback; inner mtime 03-12'),
}
_cache = {}
def get(k, n=None):
    if k not in _cache: _cache[k] = load(LISTS[k][0])
    return _cache[k][:n] if n else _cache[k]

WORDS = ['trade','crypto','fx','invest','coin','capital','bit','global','bitcoin','mine']
T7_TOP = dict(trade=7,crypto=2,fx=2,invest=0,coin=4,capital=4,bit=24,global_=21,bitcoin=3,mine=0)
T7_TOP = {('global' if k=='global_' else k): v for k, v in T7_TOP.items()}
T7_SCAM = dict(trade=9706,crypto=4458,fx=4078,invest=4025,coin=3181,capital=2926,bit=2664,bitcoin=1776,mine=1551); T7_SCAM['global']=2249
T6_TOP = dict(com=5101, net=456, org=538, online=6, ltd=0)
T6_SCAM = dict(com=27955, net=2394, org=2079, online=1264, ltd=1012)

def tld_counts(doms, rule):
    if rule == 'last':   return collections.Counter(d.rsplit('.',1)[-1] for d in doms)
    if rule == 'icann':  return collections.Counter(EXT_ICANN(d).suffix for d in doms)
    if rule == 'priv':   return collections.Counter(EXT_PRIV(d).suffix for d in doms)

def words(doms, mode):
    per = collections.Counter(); anyw = 0
    for d in doms:
        e = EXT_ICANN(d)
        if mode == 'crimson':      # src/utils/keyword_utils.py logic, stock wordninja model
            base = e.domain if not e.subdomain else e.subdomain + '.' + e.domain
            toks = set(wordninja.split(base)); hit = [w for w in WORDS if w in toks]
        elif mode == 'regonly':    # registrable label only, stock model
            toks = set(wordninja.split(e.domain)); hit = [w for w in WORDS if w in toks]
        elif mode == 'substring':
            base = e.domain if not e.subdomain else e.subdomain + '.' + e.domain
            hit = [w for w in WORDS if w in base]
        for w in hit: per[w] += 1
        anyw += bool(hit)
    return per, anyw

def pct(a, b): return f'{a:,}/{b:,} = {100*a/b:.2f}%'
def newshare(cur, prev):
    p = set(prev); n = sum(1 for d in cur if d not in p); return n, len(cur)
def maj_prevnew(path):
    n = new = 0
    with open(path, newline='') as f:
        for row in csv.DictReader(f):
            n += 1; new += int(row['PrevGlobalRank']) == -1
    return new, n

out = {}
def rec(key, val): out[key] = val; print(f'{key}: {val}')

print('#### LIST REGISTRY')
for k,(p,d,how) in LISTS.items(): print(f'{k:10s} {d}  {how}  rows={len(get(k)):,}')

print('\n#### STEP 8 — METHOD CHECK, Babylon Table 6 (top-10K column: com 5,101 net 456 org 538 online 6 ltd 0)')
for name, k, rule in [('baseline last-label 66W3X','T_2024','last'), ('V1 PSL-ICANN 66W3X','T_2024','icann'),
                      ('V2 PSL+private 66W3X','T_2024','priv'), ('V3 Tranco 2024-08-24 V9K5N','T_2024m1','last'),
                      ('V4 Tranco 2024-08-26 93VP2','T_2024p1','last'), ('V5 Majestic 2024-09-20','M_2024','last')]:
    c = tld_counts(get(k,10000), rule); got = {t:c[t] for t in T6_TOP}
    rec(f'T6check|{name}', f'{got}  exact_match={got==T6_TOP}  abs_err_sum={sum(abs(got[t]-T6_TOP[t]) for t in T6_TOP)}')
scam = [r['url'].strip().lower().rstrip('.') for r in json.load(open(CRIM))]
c = tld_counts(scam,'last'); got = {t:c[t] for t in T6_SCAM}
rec('T6check|scam column, last-label on data.json', f'{got} n={len(scam):,} exact_match={got==T6_SCAM}')

print('\n#### STEP 8 — METHOD CHECK, Babylon Table 7 (top-10K per-word counts; total 0.6%)')
for name, k, mode in [('baseline stock-model crimson-logic 66W3X','T_2024','crimson'), ('V1 registrable-label only','T_2024','regonly'),
                      ('V2 substring','T_2024','substring'), ('V3 2024-08-24 V9K5N','T_2024m1','crimson'), ('V4 2024-08-26 93VP2','T_2024p1','crimson')]:
    per, a = words(get(k,10000), mode)
    rec(f'T7check|{name}', f"{dict((w,per[w]) for w in WORDS)} any={pct(a,10000)} words_matching={sum(per[w]==T7_TOP[w] for w in WORDS)}/10 abs_err_sum={sum(abs(per[w]-T7_TOP[w]) for w in WORDS)}")
per, a = words(scam, 'crimson')
rec('T7check|scam column stock model', f"{dict((w,per[w]) for w in WORDS)} any={pct(a,len(scam))} (paper: 71%) per-word paper={T7_SCAM}")

def babylon(k):
    d = get(k,10000); c = tld_counts(d,'last'); ci = tld_counts(d,'icann')
    rec(f'1a|{k}', f"com {pct(c['com'],len(d))} (PSL-ICANN com={ci['com']:,})")
    per, a = words(d,'crimson'); rec(f'1b|{k}', f"any {pct(a,len(d))} per-word={dict((w,per[w]) for w in WORDS)}")
def tranco_paper(k):
    d = get(k); c = tld_counts(d,'last'); ci = tld_counts(d,'icann')
    rec(f'3a|{k}', f"com {pct(c['com'],len(d))} (PSL-ICANN com={ci['com']:,})")
    t10 = c.most_common(10); s = sum(v for _,v in t10); t10i = ci.most_common(10); si = sum(v for _,v in t10i)
    rec(f'3b|{k}', f"last-label top10 {pct(s,len(d))} {[t for t,_ in t10]} | PSL-ICANN top10 {pct(si,len(d))} {[t for t,_ in t10i]}")

print('\n#### FROZEN / CHURN / ORIGINAL-DATE')
for k in ['T_frozen','U_frozen','M_frozen','T_churn','U_churn','M_churn','T_2024','U_2024a','U_2024b','M_2024']: babylon(k)
for k in ['T_frozen','U_frozen','M_frozen','T_churn','U_churn','M_churn','T_2019','U_2018','M_2018']: tranco_paper(k)

print('\n#### 3c daily change (share of entries absent from previous day list)')
for a, b in [('T_2019b','T_2019'), ('U_d180111','U_d180110'), ('U_260101','U_251231'), ('U_250312','U_250311'), ('M_2018b','M_2018a')]:
    n, N = newshare(get(a), get(b)); rec(f'3c|{a} vs {b}', pct(n,N))
for k in ['M_frozen','M_churn','M_2018','M_2018b']:
    n, N = maj_prevnew(LISTS[k][0]); rec(f'3c|{k} PrevGlobalRank==-1', pct(n,N))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results_v2.json'), 'w'), indent=1)
