import csv
def load(path, n=None):
    """Return ordered list of domains (lowercased, stripped) from a top-list CSV.
    Handles Tranco/Umbrella (rank,domain) and Majestic (header; Domain col 3)."""
    out = []
    with open(path, newline='', encoding='utf-8', errors='replace') as f:
        r = csv.reader(f)
        first = next(r)
        if first[0] == 'GlobalRank':
            col = first.index('Domain')
        else:
            col = 1
            out.append(first[1].strip().lower().rstrip('.'))
        for row in r:
            out.append(row[col].strip().lower().rstrip('.'))
            if n and len(out) >= n: break
    return out[:n] if n else out
LISTS = {
 'Tranco JZWZY (2026-11-15)': 'tranco_d/top-1m.csv',
 'Umbrella (2026-11-16)': 'umbrella_d/top-1m.csv',
 'Majestic (2026-11-16)': 'majestic.csv',
}
