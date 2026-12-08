"""Check that every claim quoted in the report appears verbatim in the paper it is attributed to.

Usage: python verify/check_quotes.py PAPERS_TXT_DIR
PAPERS_TXT_DIR holds pdftotext output named <paper>.txt (see pipeline/fetch.sh aux for the PDFs).
Matching ignores line breaks, end-of-line hyphenation, ligatures, quote styles and case; a quote split by a page
break is checked as ordered fragments less than 1,500 characters apart. Nothing else is relaxed.
"""
import os
import re
import sys

QUOTES = [
    # (paper, label, verbatim text as quoted in the report)
    ('babylon_www25', '1a text', 'accounting for 64% of all scam websites and 50% of the top 10K dataset'),
    ('babylon_www25', '1a list/date', 'top 10K websites listed by Tranco [37] as of August 25, 2024'),
    ('babylon_www25', '1b', 'only 10 words from the Domain Selection module'),
    ('babylon_www25', '1b', 'compared to 0.6% of websites in the Tranco top 10K'),
    ('babylon_www25', '1d', 'found in 36% of the top 10K Tranco sites'),
    ('weakdh_ccs15', '2a', 'this attack applies to 8.4% of Alexa Top Million HTTPS sites'),
    ('weakdh_ccs15', '2a/2d', '68.3% supported DHE and 8.4% supported DHE_EXPORT'),
    ('weakdh_ccs15', '2a denominator', 'Of 539,000 HTTPS sites among Top 1M domains'),
    ('weakdh_ccs15', '2b', 'allowing us to compromise connections to 7% of Alexa Top Million HTTPS sites'),
    ('weakdh_ccs15', '2b', 'about 7.8% of HTTPS servers among Alexa Top Million domains'),
    ('weakdh_ccs15', '2c', ('17.9% of connections with Top 1M sites could be', 'passively eavesdropped')),  # page break
    ('weakdh_ccs15', 'Table 3', '45,100 (8.4%)'), ('weakdh_ccs15', 'Table 3', '98,500 (17.9%)'), ('weakdh_ccs15', 'Table 3', '132,000 (24.0%)'),
    ('weakdh_ccs15', '2b', '7.8% of HTTPS servers among Alexa Top Million domains'),
    ('weakdh_ccs15', '2c', 'would allow passive eavesdropping on 18% of popular HTTPS sites'),
    ('weakdh_ccs15', '2c', '17.9% of connections with Top 1M sites'),
    ('weakdh_ccs15', '2d', '68.3% of Alexa Top 1M sites support DHE'),
    ('weakdh_ccs15', 'date', 'The scans took place in March 2015'),
    ('tranco_ndss19', '3a', ".com TLD is by far the most popular, at almost half of Alexa's and Majestic's list and 71% of Quantcast's list"),
    # split by a page break in the PDF (footnote + page number between 'of' and 'every list')
    ('tranco_ndss19', '3b', ('10 TLDs capture more than 73% of', 'every list. The .com TLD is by far')),
    ('tranco_ndss19', '3c Tranco', 'on average less than 0.6% changes daily'),
    ('tranco_ndss19', '3c Majestic', 'usually changing at most 1% per day'),
    ('tranco_ndss19', '3c Umbrella', "for Umbrella's list this climbs to on average 10%"),
    ('tranco_ndss19', '3 dates', 'lists obtained between January 1 and November 30, 2018'),
    ('tranco_ndss19', '3d', 'only 49% responded with status code 200'),
    ('tranco_ndss19', '3d', 'the Umbrella list only has 49% real sites'),
    ('tranco_ndss19', '3e', 'At 0.22% of its list, Majestic has the most sites that are flagged as potentially harmful'),
    ('tranco_ndss19', '3f', '1.06% of the top one million and 4% of the top 10 000'),
    ('tranco_ndss19', 'Umbrella launch', 'consisting of one million entries since December 2016'),
    ('tranco_ndss19', 'Majestic launch', 'consisting of one million websites7 since October 2012'),
    ('gfwatch_sec21', '4', 'Only 1.3% of them are among the top 100K most popular domains'),
    ('gfwatch_sec21', '4', '13.3% of the base censored domains fall within the list'),
    ('gfwatch_sec21', '4 denominator', 'popularity ranking for the 138.7K blocked base domains'),
    ('heartbleed_imc14', '5a/5b', 'over 73% of vulnerable certificates had yet to be reissued and over 87% had yet to be revoked'),
    ('heartbleed_imc14', '5a', 'The remaining 79,060 (73.3%) vulnerable certificates'),
    ('heartbleed_imc14', '5a', 'we find 107,712 vulnerable certificates'),
    ('heartbleed_imc14', '5b', 'over 87% of all certificates we found to be vulnerable have yet to be revoked'),
    ('heartbleed_imc14', '5c', 'The Leaf Set certificates cover 166,124 (16.6%) of the Alexa Top-1M domains'),
    ('heartbleed_imc14', '5c list date', 'Alexa Top-1M domains [2] as observed on April 28, 2014'),
    ('carlini_sp24', '6a', 'we could have poisoned 0.01% of the LAION-400M or COYO-700M datasets for just $60 USD'),
    ('carlini_sp24', '6a', 'At least 0.01% of each dataset can be controlled for less that $60 USD per year'),
    ('carlini_sp24', '6b', 'already 0.1% of the images were hosted on expired domains that cost fewer than $1,000 USD to purchase'),
]


def norm(s):
    s = s.replace('ﬁ', 'fi').replace('ﬂ', 'fl').replace('’', "'").replace('‘', "'")
    s = s.replace('“', '"').replace('”', '"').replace('–', '-').replace('—', '-')
    s = re.sub(r'-\s*\n\s*', '', s)          # end-of-line hyphenation
    s = re.sub(r'\s+', ' ', s)
    return s.lower()


d = sys.argv[1]
texts = {}
bad = 0
for paper, label, q in QUOTES:
    if paper not in texts:
        texts[paper] = norm(open(os.path.join(d, paper + '.txt'), encoding='utf-8', errors='replace').read())
    if isinstance(q, tuple):  # fragments in order, split only by a page break (footnote, page number, figure labels)
        pos = [texts[paper].find(norm(f)) for f in q]
        ok = all(p >= 0 for p in pos) and all(0 < b - a < 1500 for a, b in zip(pos, pos[1:]))
        q = ' [...] '.join(q)
    else:
        nq = norm(q)
        ok = nq in texts[paper] or nq.replace('-', '') in texts[paper]
    bad += not ok
    print(f"{'FOUND  ' if ok else 'MISSING'} {paper:17s} {label:16s} {q}")
print(f'{len(QUOTES) - bad}/{len(QUOTES)} found')
sys.exit(1 if bad else 0)
