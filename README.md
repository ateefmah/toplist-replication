# Do top-list claims survive a change of list?

This repo replicates "X% of the top sites" claims from six security papers on three top-sites lists (Tranco, Cisco Umbrella, Majestic Million). The lists were frozen on 2026-11-16, and each claim was also checked against archived lists from the paper's own date.

Of 20 extracted claims, **6 could be recomputed** from public data without contacting any listed site. Of those 6:

- **1 reverses outright:** the Tranco paper's "< 0.6% daily change" is 0.805% today.
- **1 reverses on one list** under one suffix rule: Tranco's top-10 TLD share under the public-suffix rule.
- **1 can't be reproduced even on the paper's own list:** Babylon Table 2's hosting column.

The other 14 claims can only be observed by contacting the sites, depend on data that was never published, or describe a past window.

| Claim (paper) | Paper said | Tranco | Umbrella | Majestic |
|---|---|---|---|---|
| 1a `.com` share of top 10K (Muzammil et al., WWW '25) | 50% | 50.64% · HOLDS | 63.71% · WEAKENS | 48.28% · HOLDS |
| 1b crypto keywords in top 10K (same) | 0.6% | 0.54% · HOLDS | 1.00% · WEAKENS | 0.71% · HOLDS |
| 1c top-10K share on the 10 scam-heavy hosts (same) | ~16% | 42.69% · WEAKENS | 23.34% · WEAKENS | 45.39% · WEAKENS |
| 3a `.com` share of list (Le Pochat et al., NDSS '19) | "almost half" | 42.30% · WEAKENS | 50.05% · HOLDS | 42.26% · WEAKENS |
| 3b top-10 TLDs share (same) | > 73% | 66.69% · WEAKENS (PSL: 64.38%, REVERSES) | 82.89% · HOLDS | 74.40% · HOLDS (PSL: 70.88%, WEAKENS) |
| 3c daily change (same) | "on average less than 0.6%" (Tranco) / "on average 10%" (Umbrella) / "usually … at most 1%" (Majestic) | **0.805% (30-day mean) · REVERSES** | 8.05% · WEAKENS | 1.34% · HOLDS |

Every other claim is NOT RECOMPUTABLE, each with a reason code and evidence. These are WeakDH (CCS '15), GFWatch (USENIX Sec '21), Heartbleed (IMC '14), Carlini et al. (S&P '24), and Babylon's jQuery figure. The full per-claim write-up, including tiers, reason codes, the verdict tolerance, list-existence checks, churn and the evidence appendix, is in [`report/replication_report.md`](report/replication_report.md).

**Read [`docs/LIMITATIONS.md`](docs/LIMITATIONS.md) before citing any number here.** The verdict tolerance was chosen by the analyst, two of the approximations are generous, and two frozen inputs were not archived.

## What's here

```
run.sh                       fetch -> check hashes -> re-run everything -> diff vs recorded results
pipeline/fetch.sh            downloads public inputs only (Tranco archive, Wayback, OpenINTEL, papers)
pipeline/tranco_daily.sh     consecutive daily Tranco lists + day-over-day change (claim 3c)
pipeline/check.sh            logged availability check (URL, UTC time, HTTP status, bytes)
replication/analyze.py       claims 1a, 1b, 3a, 3b, 3c and the method-check variants
replication/hosting_1c.py    claim 1c from OpenINTEL DNS data + iptoasn
replication/provider_map.py  IP -> provider mapping, validated against the paper's own labels
replication/daily_mean.py    30-day mean daily change from the daily log
config/                      every input pinned: Tranco list IDs, Wayback captures, OpenINTEL days, SHA-256s
results/recorded_2026-11/    the results as computed in November 2026
results/rerun_*/             a later re-run from freshly downloaded inputs, with diffs
evidence/                    availability checks, provenance headers, download logs, hashes
report/                      the full replication report
archive/                     the original November scripts, unedited, for provenance
docs/LIMITATIONS.md          where the analysis is weak, and why
```

## Reproduce it

You need Python 3.10–3.13 (pyarrow 18 has no wheel for 3.15), curl, and about 5 GB of disk.

```bash
python3.13 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
```

```bash
./run.sh
```

For claim 1c, read the [OpenINTEL terms](https://openintel.nl/download/terms/) first, then:

```bash
OPENINTEL_TERMS_ACCEPTED=yes ./run.sh
```

`run.sh` does the following:

1. Downloads every pinned input.
2. Checks each one against the SHA-256 recorded in November.
3. Re-runs every analysis.
4. Diffs the output against `results/recorded_2026-11/`.

Results go to `results/rerun_<date>/`.

To check that every quoted claim appears verbatim in its paper (needs `pdftotext`):

```bash
mkdir -p data/papers_txt && for f in data/papers/*.pdf; do pdftotext "$f" "data/papers_txt/$(basename "$f" .pdf).txt"; done
```

```bash
python3 verify/check_quotes.py data/papers_txt
```

**Verified 2026-12-08:** every input that can still be downloaded (34 of 37) was fetched again from scratch, and each was byte-identical to the November copy. Every result that could be recomputed came out identical, and none changed. All 43 quoted claims match the papers verbatim. See [`results/rerun_2026-12-08/VERIFICATION.md`](results/rerun_2026-12-08/VERIFICATION.md).

**What cannot be re-run from scratch:**
- **The frozen Umbrella (2026-11-16) and Majestic (2026-11-15) lists.** Both providers overwrite the same URL daily, Wayback has no capture of either day, and the original files were not kept. Their hashes are recorded, and every cell that needs them shows `SKIPPED` on a re-run. The frozen Tranco list is fine, because Tranco archives by ID (`JZWZY`).
- **Claim 3c for Tranco** uses 61 consecutive daily lists. The per-day log is in `evidence/tranco_daily_log.tsv`, and re-running it means re-downloading the window:

```bash
DAILY_START=2026-09-16 DAILY_END=2026-11-15 ./pipeline/fetch.sh daily
```

To make a new freeze of your own:

```bash
./pipeline/fetch.sh frozen
```

Then keep the files.

## Measurement ethics

The rule for this study was never to visit, resolve, connect to or scan a domain that appears in a list. All computation here is offline, on downloaded files. Claim 1c uses DNS answers that OpenINTEL had already measured and published; this pipeline resolves nothing itself. The download hosts themselves (tranco-list.eu, amazonaws.com, majestic.com, github.com, arxiv.org …) also appear in the lists. They were contacted only as file distributors. During the original analysis the agent also checked the HTTP status of a few listed project sites; `docs/LIMITATIONS.md` flags that as a breach of the rule's spirit.

## Data sources and attribution

- **Tranco:** Le Pochat et al., "Tranco: A Research-Oriented Top Sites Ranking Hardened Against Manipulation", NDSS 2019. Lists by ID from tranco-list.eu.
- **Cisco Umbrella** and **Majestic Million** top-1M lists: archived copies via the [Internet Archive Wayback Machine](https://web.archive.org).
- **Crimson scam dataset:** Muzammil et al., WWW 2025, [pragseclab/Crimson](https://github.com/pragseclab/Crimson), pinned at commit `b040e2d`.
- **iptoasn.com** IP-to-ASN table (via Wayback, 2026-11-01 version).
- **OpenINTEL** (claim 1c): "The research leading to these results was made possible by OpenINTEL (https://www.openintel.nl/), a joint project of the University of Twente, SIDN, NLnet Labs and SURF." OpenINTEL open data is CC BY-NC-SA 4.0. This repo contains only aggregate counts derived from it, no raw records. Anyone downloading the data through `fetch.sh` must accept OpenINTEL's terms themselves.
- Papers are not redistributed; `pipeline/fetch.sh aux` downloads them from their public hosts.

## Licence

Code: MIT (see `LICENSE`). Derived results from OpenINTEL data (claim 1c files) follow CC BY-NC-SA 4.0.
