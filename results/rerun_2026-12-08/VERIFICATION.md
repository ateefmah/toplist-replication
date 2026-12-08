# Re-run of 2026-12-08: verification against the November 2026 results

Every input was downloaded again from scratch with `pipeline/fetch.sh`, and every analysis was re-run with `run.sh`.

| Check | Result |
|---|---|
| Inputs vs. recorded SHA-256 (`input_hashes.txt`) | 34 byte-identical, 0 different, 3 missing |
| `replication.analyze` vs. recorded (`diff_analyze.txt`) | 51 identical, 9 skipped, 0 changed |
| `replication.hosting_1c` vs. recorded (`diff_hosting_1c.txt`) | 7 identical, 2 skipped, 0 changed |
| 1c method-check variants | identical |
| Provider-mapping validation (recall / precision vs. the paper's labels) | identical |
| Claim 3c 30-day mean daily change (from the logged daily counts) | identical: 0.805% and 0.680% |
| Every quoted claim vs. the paper PDFs (`verify/check_quotes.py`, `quote_check.txt`) | 43/43 verbatim |

**The 3 missing inputs**:
- The frozen Umbrella list (2026-11-16) and Majestic list (2026-11-15). Both providers overwrite their download URL every day, the Wayback Machine has no capture of either day, and the original files were not kept. All 11 skipped cells depend on these two files.
- The Tranco daily zip of 2026-11-15. It isn't needed: its content is identical to list `JZWZY`, which was re-downloaded and matches.

**Quote check.** This found and fixed two errors in the report:
- The Tranco-paper 3e quote had dropped two words ("the most sites **that are** flagged as potentially harmful").
- The earlier draft had placed the WeakDH 539,000-sites sentence in §3.3; it is in §3.1.

The section and table locations for WeakDH, Heartbleed and Carlini are now given in the report and were checked against the PDFs. The Babylon PDF now served by securitee.org is a different file from the one read in November, but every number the repo uses from it (Tables 2, 4, 6 and 7, and §3.1) is unchanged.

**Claim 3c for Tranco** was not re-downloaded. That would need all 61 daily lists. The mean above is recomputed from the per-day counts and hashes logged in `evidence/tranco_daily_log.tsv`.
