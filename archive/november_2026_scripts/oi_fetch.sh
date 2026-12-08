#!/bin/bash
# oi_fetch.sh OUTDIR "source/yyyy/mm/dd" ...  -- downloads each OpenINTEL toplist day (public object store),
# logs URL/time/size/sha256/ETag/Last-Modified. Accepting the OpenINTEL terms was done once in the browser (user-approved).
OUT="$1"; shift; LOG="$OUT/oi_fetch_log.tsv"
[ -f "$LOG" ] || printf 'tag\turl\tretrieved_utc\tbytes\tsha256\tetag\tlast_modified\n' > "$LOG"
for spec in "$@"; do
  src=$(echo "$spec" | cut -d/ -f1); y=$(echo "$spec" | cut -d/ -f2); m=$(echo "$spec" | cut -d/ -f3); d=$(echo "$spec" | cut -d/ -f4)
  prefix="fdns/basis=toplist/source=$src/year=$y/month=$m/day=$d/"
  key=$(curl -sS "https://object.openintel.nl/openintel-public?prefix=$prefix" | grep -o '<Key>[^<]*</Key>' | head -1 | sed 's/<[^>]*>//g')
  url="https://object.openintel.nl/openintel-public/$key"; tag="${src}_${y}-${m}-${d}"
  t=$(date -u +%FT%TZ)
  curl -sS -D "$OUT/$tag.hdr" -o "$OUT/$tag.parquet" "$url"
  b=$(stat -f %z "$OUT/$tag.parquet"); sha=$(shasum -a 256 "$OUT/$tag.parquet" | cut -c1-64)
  et=$(grep -i '^etag' "$OUT/$tag.hdr" | cut -d' ' -f2- | tr -d '\r'); lm=$(grep -i '^last-modified' "$OUT/$tag.hdr" | cut -d' ' -f2- | tr -d '\r')
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$tag" "$url" "$t" "$b" "$sha" "$et" "$lm" >> "$LOG"
done
echo DONE >> "$LOG"
