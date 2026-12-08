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

**The 3 missing inputs**:
- The frozen Umbrella list (2026-11-16) and Majestic list (2026-11-15). Both providers overwrite their download URL every day, the Wayback Machine has no capture of either day, and the original files were not kept. All 11 skipped cells depend on these two files.
- The Tranco daily zip of 2026-11-15. It isn't needed: its content is identical to list `JZWZY`, which was re-downloaded and matches.

**Claim 3c for Tranco** was not re-downloaded. That would need all 61 daily lists. The mean above is recomputed from the per-day counts and hashes logged in `evidence/tranco_daily_log.tsv`.
