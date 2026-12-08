#!/bin/bash
# run.sh -- fetch the public inputs, check them against the recorded hashes, re-run every analysis,
# and diff the results against those recorded in November 2026.
#   ./run.sh                                  (inputs go to ./data, about 5 GB)
#   DATA=/big/disk ./run.sh                   (put inputs elsewhere)
#   OPENINTEL_TERMS_ACCEPTED=yes ./run.sh     (needed for claim 1c; read https://openintel.nl/download/terms/ first)
set -u -o pipefail
ROOT=$(cd "$(dirname "$0")" && pwd)
export DATA=${DATA:-$ROOT/data}
PY=${PY:-python3}
"$PY" -c 'import pyarrow, tldextract, wordninja' || { echo "missing packages: pip install -r requirements.txt"; exit 1; }
OUT="$ROOT/results/rerun_$(date -u +%F)"
mkdir -p "$OUT"
cd "$ROOT"

echo "== 1. fetch public inputs"
bash pipeline/fetch.sh tranco
bash pipeline/fetch.sh wayback
bash pipeline/fetch.sh aux
bash pipeline/fetch.sh openintel || echo "OpenINTEL not fetched: claim 1c will be SKIPPED"

echo "== 2. check inputs against the hashes recorded in November 2026"
"$PY" verify/verify_inputs.py "$DATA" | tee "$OUT/input_hashes.txt"

echo "== 3. re-run the analyses"
set -e
"$PY" -m replication.provider_map "$DATA/wayback/ip2asn-v4.tsv.gz" "$DATA/aux/crimson_data.json" | tee "$OUT/provider_map_validation.txt"
"$PY" -m replication.analyze "$DATA" "$OUT/results_analyze.json" | tee "$OUT/results_analyze.txt"
"$PY" -m replication.hosting_1c "$DATA" "$OUT/results_hosting_1c.json" | tee "$OUT/results_hosting_1c.txt"
"$PY" -m replication.hosting_1c_variants "$DATA" "$OUT/results_1c_variants.txt"
"$PY" -m replication.daily_mean evidence/tranco_daily_log.tsv | tee "$OUT/results_3c_daily_mean.txt"
set +e

echo "== 4. diff against the recorded results"
"$PY" verify/compare_results.py results/recorded_2026-11/results_analyze.json "$OUT/results_analyze.json" | tee "$OUT/diff_analyze.txt"
"$PY" verify/compare_results.py results/recorded_2026-11/results_hosting_1c.json "$OUT/results_hosting_1c.json" | tee "$OUT/diff_hosting_1c.txt"
echo "Re-run written to $OUT"
