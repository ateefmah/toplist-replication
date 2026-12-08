"""List-derived claims: 1a (Babylon .com share), 1b (Babylon keywords), 3a/3b (Tranco-paper TLD shares),
3c (daily change), plus the step-8 method-check variants. Offline: reads list files only.

Usage: python -I -m replication.analyze DATA_DIR OUT_JSON
"""
import collections
import csv
import json
import os
import sys

import tldextract
import wordninja

from replication.common import LISTS, load, path, have

DATA, OUT = sys.argv[1], sys.argv[2]
# bundled public-suffix snapshot: no network fetch
EXT_ICANN = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None, include_psl_private_domains=False)
EXT_PRIV = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None, include_psl_private_domains=True)

WORDS = ['trade', 'crypto', 'fx', 'invest', 'coin', 'capital', 'bit', 'global', 'bitcoin', 'mine']
T7_TOP = dict(trade=7, crypto=2, fx=2, invest=0, coin=4, capital=4, bit=24, bitcoin=3, mine=0)
T7_TOP['global'] = 21
T7_SCAM = dict(trade=9706, crypto=4458, fx=4078, invest=4025, coin=3181, capital=2926, bit=2664, bitcoin=1776, mine=1551)
T7_SCAM['global'] = 2249
T6_TOP = dict(com=5101, net=456, org=538, online=6, ltd=0)
T6_SCAM = dict(com=27955, net=2394, org=2079, online=1264, ltd=1012)

_cache = {}
out = {}


def get(key, n=None):
    if key not in _cache:
        _cache[key] = load(path(DATA, key))
    return _cache[key][:n] if n else _cache[key]


def rec(key, val):
    out[key] = val
    print(f'{key}: {val}', flush=True)


def tld_counts(doms, rule):
    if rule == 'last':
        return collections.Counter(d.rsplit('.', 1)[-1] for d in doms)
    ext = EXT_ICANN if rule == 'icann' else EXT_PRIV
    return collections.Counter(ext(d).suffix for d in doms)


def words(doms, mode):
    """Crimson's keyword_utils.py logic with the STOCK wordninja model (the paper's custom model is unpublished)."""
    per = collections.Counter()
    anyw = 0
    for d in doms:
        e = EXT_ICANN(d)
        base = e.domain if not e.subdomain else e.subdomain + '.' + e.domain
        if mode == 'crimson':
            toks = set(wordninja.split(base))
            hit = [w for w in WORDS if w in toks]
        elif mode == 'regonly':
            toks = set(wordninja.split(e.domain))
            hit = [w for w in WORDS if w in toks]
        else:  # substring
            hit = [w for w in WORDS if w in base]
        for w in hit:
            per[w] += 1
        anyw += bool(hit)
    return per, anyw


def pct(a, b):
    return f'{a:,}/{b:,} = {100 * a / b:.2f}%'


def skip(label, keys):
    missing = [k for k in keys if not have(DATA, k)]
    if missing:
        rec(label, 'SKIPPED: missing input ' + ', '.join(f'{k} ({LISTS[k][0]})' for k in missing))
        return True
    return False


print('#### LIST REGISTRY')
for k, (p, d, how) in LISTS.items():
    print(f'{k:10s} {d}  {how}  {"present" if have(DATA, k) else "MISSING"}')

print('\n#### METHOD CHECK: Babylon Table 6, top-10K column (com 5,101 net 456 org 538 online 6 ltd 0)')
for name, k, rule in [('baseline last-label 66W3X', 'T_2024', 'last'), ('V1 PSL-ICANN 66W3X', 'T_2024', 'icann'),
                      ('V2 PSL+private 66W3X', 'T_2024', 'priv'), ('V3 Tranco 2024-08-24 V9K5N', 'T_2024m1', 'last'),
                      ('V4 Tranco 2024-08-26 93VP2', 'T_2024p1', 'last'), ('V5 Majestic 2024-09-20', 'M_2024', 'last')]:
    if skip(f'T6check|{name}', [k]):
        continue
    c = tld_counts(get(k, 10000), rule)
    got = {t: c[t] for t in T6_TOP}
    rec(f'T6check|{name}', f'{got}  exact_match={got == T6_TOP}  abs_err_sum={sum(abs(got[t] - T6_TOP[t]) for t in T6_TOP)}')

crim = os.path.join(DATA, 'aux/crimson_data.json')
scam = [r['url'].strip().lower().rstrip('.') for r in json.load(open(crim))] if os.path.exists(crim) else []
if scam:
    c = tld_counts(scam, 'last')
    got = {t: c[t] for t in T6_SCAM}
    rec('T6check|scam column, last-label on data.json', f'{got} n={len(scam):,} exact_match={got == T6_SCAM}')

print('\n#### METHOD CHECK: Babylon Table 7, top-10K per-word counts (total 0.6%)')
for name, k, mode in [('baseline stock-model crimson-logic 66W3X', 'T_2024', 'crimson'), ('V1 registrable-label only', 'T_2024', 'regonly'),
                      ('V2 substring', 'T_2024', 'substring'), ('V3 2024-08-24 V9K5N', 'T_2024m1', 'crimson'),
                      ('V4 2024-08-26 93VP2', 'T_2024p1', 'crimson')]:
    if skip(f'T7check|{name}', [k]):
        continue
    per, a = words(get(k, 10000), mode)
    rec(f'T7check|{name}', f"{dict((w, per[w]) for w in WORDS)} any={pct(a, 10000)} "
        f"words_matching={sum(per[w] == T7_TOP[w] for w in WORDS)}/10 abs_err_sum={sum(abs(per[w] - T7_TOP[w]) for w in WORDS)}")
if scam:
    per, a = words(scam, 'crimson')
    rec('T7check|scam column stock model', f"{dict((w, per[w]) for w in WORDS)} any={pct(a, len(scam))} (paper: 71%) per-word paper={T7_SCAM}")

print('\n#### 1a / 1b (top 10K) and 3a / 3b (full list)')
for k in ['T_frozen', 'U_frozen', 'M_frozen', 'T_churn', 'U_churn', 'M_churn', 'T_2024', 'U_2024a', 'U_2024b', 'M_2024']:
    if skip(f'1a|{k}', [k]):
        skip(f'1b|{k}', [k])
        continue
    d = get(k, 10000)
    c, ci = tld_counts(d, 'last'), tld_counts(d, 'icann')
    rec(f'1a|{k}', f"com {pct(c['com'], len(d))} (PSL-ICANN com={ci['com']:,})")
    per, a = words(d, 'crimson')
    rec(f'1b|{k}', f"any {pct(a, len(d))} per-word={dict((w, per[w]) for w in WORDS)}")
for k in ['T_frozen', 'U_frozen', 'M_frozen', 'T_churn', 'U_churn', 'M_churn', 'T_2019', 'U_2018', 'M_2018']:
    if skip(f'3a|{k}', [k]):
        skip(f'3b|{k}', [k])
        continue
    d = get(k)
    c, ci = tld_counts(d, 'last'), tld_counts(d, 'icann')
    rec(f'3a|{k}', f"com {pct(c['com'], len(d))} (PSL-ICANN com={ci['com']:,})")
    t10, t10i = c.most_common(10), ci.most_common(10)
    rec(f'3b|{k}', f"last-label top10 {pct(sum(v for _, v in t10), len(d))} {[t for t, _ in t10]} | "
        f"PSL-ICANN top10 {pct(sum(v for _, v in t10i), len(d))} {[t for t, _ in t10i]}")

print('\n#### 3c daily change (share of entries absent from the previous day\'s list)')
for a, b in [('T_2019b', 'T_2019'), ('U_d180111', 'U_d180110'), ('U_260101', 'U_251231'), ('U_250312', 'U_250311'), ('M_2018b', 'M_2018a')]:
    if skip(f'3c|{a} vs {b}', [a, b]):
        continue
    prev = set(get(b))
    n = sum(1 for x in get(a) if x not in prev)
    rec(f'3c|{a} vs {b}', pct(n, len(get(a))))
for k in ['M_frozen', 'M_churn', 'M_2018', 'M_2018b']:
    if skip(f'3c|{k} PrevGlobalRank==-1', [k]):
        continue
    n = new = 0
    with open(path(DATA, k), newline='') as f:
        for row in csv.DictReader(f):
            n += 1
            new += int(row['PrevGlobalRank']) == -1
    rec(f'3c|{k} PrevGlobalRank==-1', pct(new, n))

json.dump(out, open(OUT, 'w'), indent=1)
