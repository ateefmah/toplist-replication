#!/bin/bash
# oi_repair.sh OUTDIR "source/yyyy/mm/dd" ... -- resume a truncated OpenINTEL download until it matches the
# object store's listed <Size>; logs to OUTDIR/oi_repair_log.tsv. Up to 20 resume attempts per file.
OUT="$1"; shift; LOG="$OUT/oi_repair_log.tsv"
[ -f "$LOG" ] || printf 'tag\turl\tfinished_utc\tlisted_bytes\tgot_bytes\tattempts\tsha256\tstatus\n' > "$LOG"
for spec in "$@"; do
  src=$(echo "$spec" | cut -d/ -f1); y=$(echo "$spec" | cut -d/ -f2); m=$(echo "$spec" | cut -d/ -f3); d=$(echo "$spec" | cut -d/ -f4)
  curl -sS "https://object.openintel.nl/openintel-public?prefix=fdns/basis=toplist/source=$src/year=$y/month=$m/day=$d/" > "$OUT/_list.xml"
  key=$(grep -o '<Key>[^<]*</Key>' "$OUT/_list.xml" | head -1 | sed 's/<[^>]*>//g')
  want=$(grep -o '<Size>[^<]*</Size>' "$OUT/_list.xml" | head -1 | sed 's/<[^>]*>//g')
  url="https://object.openintel.nl/openintel-public/$key"; tag="${src}_${y}-${m}-${d}"; f="$OUT/$tag.parquet"
  n=0; got=$(stat -f %z "$f" 2>/dev/null || echo 0)
  while [ "$got" != "$want" ] && [ $n -lt 20 ]; do
    n=$((n+1)); curl -sS --retry 5 --retry-delay 5 -C - -o "$f" "$url"; got=$(stat -f %z "$f"); sleep 2
  done
  st=OK; [ "$got" = "$want" ] || st=INCOMPLETE
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$tag" "$url" "$(date -u +%FT%TZ)" "$want" "$got" "$n" "$(shasum -a 256 "$f" | cut -c1-64)" "$st" >> "$LOG"
done
echo DONE >> "$LOG"
