import sys, collections, wordninja, tldextract
sys.path.insert(0, sys.argv[1]); from common import load
ext = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None)  # bundled PSL snapshot, no network
WORDS = ['trade','crypto','fx','invest','coin','capital','bit','global','bitcoin','mine']
TLDS = ['com','net','org','online','ltd']
def analyse(name, path, N=10000):
    doms = load(path, N); n = len(doms)
    tld = collections.Counter(d.rsplit('.',1)[-1] for d in doms)
    per_w = collections.Counter(); per_sub = collections.Counter(); anyw = 0; anysub = 0
    for d in doms:
        e = ext(d); base = e.domain if not e.subdomain else e.subdomain + '.' + e.domain
        toks = set(wordninja.split(base))
        hit = [w for w in WORDS if w in toks]
        for w in hit: per_w[w] += 1
        anyw += bool(hit)
        sh = [w for w in WORDS if w in base]
        for w in sh: per_sub[w] += 1
        anysub += bool(sh)
    print(f'## {name}  N={n}')
    print('  TLD   : ' + '  '.join(f'{t}={tld[t]} ({100*tld[t]/n:.2f}%)' for t in TLDS) + f'  top5-sum={sum(tld[t] for t in TLDS)}')
    print('  words (wordninja default model): ' + ' '.join(f'{w}={per_w[w]}' for w in WORDS) + f'  ANY={anyw}/{n} = {100*anyw/n:.2f}%')
    print('  words (plain substring)        : ' + ' '.join(f'{w}={per_sub[w]}' for w in WORDS) + f'  ANY={anysub}/{n} = {100*anysub/n:.2f}%')
for a in sys.argv[2:]:
    name, path = a.split('=',1); analyse(name, path)
