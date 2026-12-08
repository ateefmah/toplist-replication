"""Claim 3c (Tranco): 30-day mean daily change from a tranco_daily.sh log.

Mean = (sum of new entries over the window) / (days x 1,000,000): each day's share of entries absent
from the previous day's list, averaged over equal-size lists.

Usage: python -I -m replication.daily_mean DAILY_LOG.tsv
"""
import sys

rows = [l.rstrip('\n').split('\t') for l in open(sys.argv[1]) if l[:1].isdigit()]


def window(lo, hi):
    sel = [r for r in rows if lo <= r[0] <= hi and r[5] != 'NA']
    n = sum(int(r[5]) for r in sel)
    total = 1_000_000 * len(sel)
    print(f'{lo}..{hi}: days={len(sel)} new={n:,}/{total:,} = mean {100 * n / total:.3f}%  '
          f'min {min(float(r[6]) for r in sel):.3f}%  max {max(float(r[6]) for r in sel):.3f}%')


window('2026-10-17', '2026-11-15')  # ending at the freeze list (JZWZY, 2026-11-15)
window('2026-09-17', '2026-10-16')  # month earlier (ending at 64VVX)
