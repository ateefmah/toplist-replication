"""Shared helpers: list loading and the registry of every list file the analysis uses.

All paths are relative to the data directory ($DATA, default ./data) filled by pipeline/fetch.sh.
"""
import csv
import os


def load(path, n=None):
    """Ordered list of domains (lowercased, trailing dot stripped) from a top-list CSV.

    Tranco and Umbrella files are `rank,domain` with no header. Majestic files have a header
    starting `GlobalRank` and the domain in the `Domain` column. `n` keeps only the first n rows.
    """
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
            if n and len(out) >= n:
                break
    return out[:n] if n else out


# key -> (path under $DATA, effective list date, how the date was established)
LISTS = {
    # frozen lists (fetched 2026-11-16 01:40 UTC)
    'T_frozen':  ('lists/tranco_JZWZY.csv', '2026-11-15', 'Tranco ID JZWZY'),
    'U_frozen':  ('lists/umbrella_frozen_2026-11-16/top-1m.csv', '2026-11-16', 'zip inner mtime 2026-11-16 01:08 (NOT ARCHIVED: see README)'),
    'M_frozen':  ('lists/majestic_frozen_2026-11-15.csv', '2026-11-15', 'HTTP Last-Modified 2026-11-15 06:00:24 GMT (NOT ARCHIVED: see README)'),
    # month-earlier lists (churn)
    'T_churn':   ('lists/tranco_64VVX.csv', '2026-10-16', 'Tranco ID 64VVX'),
    'U_churn':   ('wayback/umb_20261022105246/top-1m.csv', '2026-10-22', 'Wayback 20261022105246'),
    'M_churn':   ('wayback/maj_20261020160743.csv', '2026-10-20', 'Wayback 20261020160743'),
    # Babylon paper date (2024-08-25) and neighbours
    'T_2024':    ('lists/tranco_66W3X.csv', '2024-08-25', 'Tranco ID 66W3X'),
    'T_2024m1':  ('lists/tranco_V9K5N.csv', '2024-08-24', 'Tranco ID V9K5N'),
    'T_2024p1':  ('lists/tranco_93VP2.csv', '2024-08-26', 'Tranco ID 93VP2'),
    'U_2024a':   ('wayback/umb_20240729194119/top-1m.csv', '2024-07-29', 'Wayback 20240729194119'),
    'U_2024b':   ('wayback/umb_20240921000859/top-1m.csv', '2024-09-20', 'Wayback 20240921000859'),
    'M_2024':    ('wayback/maj_20240921000929.csv', '2024-09-20', 'Wayback 20240921000929'),
    # Tranco paper era (2018) and the earliest Tranco lists
    'T_2019':    ('lists/tranco_RNVW.csv', '2019-02-18', 'Tranco ID RNVW (earliest archived)'),
    'T_2019b':   ('lists/tranco_RJYY.csv', '2019-02-19', 'Tranco ID RJYY'),
    'U_2018':    ('wayback/umb_20180514010002/top-1m.csv', '2018-05-13', 'Wayback 20180514010002'),
    'M_2018':    ('wayback/maj_20180512000013.csv', '2018-05-11', 'Wayback 20180512000013'),
    'M_2018a':   ('wayback/maj_20180509000009.csv', '2018-05-08', 'Wayback 20180509000009'),
    'M_2018b':   ('wayback/maj_20180510000012.csv', '2018-05-09', 'Wayback 20180510000012'),
    'U_d180110': ('wayback/umb_dated_2018-01-10/top-1m.csv', '2018-01-10', 'Cisco dated file via Wayback'),
    'U_d180111': ('wayback/umb_dated_2018-01-11/top-1m.csv', '2018-01-11', 'Cisco dated file via Wayback'),
    'U_251231':  ('wayback/umb_20251231081148/top-1m.csv', '2025-12-31', 'Wayback'),
    'U_260101':  ('wayback/umb_20260101232914/top-1m.csv', '2026-01-01', 'Wayback'),
    'U_250311':  ('wayback/umb_20250311233838/top-1m.csv', '2025-03-11', 'Wayback'),
    'U_250312':  ('wayback/umb_20250312183128/top-1m.csv', '2025-03-12', 'Wayback'),
}


def path(data, key):
    return os.path.join(data, LISTS[key][0])


def have(data, key):
    return os.path.exists(path(data, key))
