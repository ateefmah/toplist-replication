#!/bin/bash
# Usage: tranco_daily.sh OUTDIR START END  -- downloads each daily Tranco list, logs id/sha/rows,
# and the share of entries not present in the previous day's list. Keeps only the last file.
OUT="$1"; d="$2"; END="$3"; prev=""; LOG="$OUT/daily_log.tsv"
echo -e "date\tlist_id\tretrieved_utc\tsha256\trows\tnew_vs_prev\tshare_new" > "$LOG"
while [ "$d" != "$(date -j -v+1d -f %F "$END" +%F)" ]; do
  for t in 1 2 3 4 5; do code=$(curl -sS -o "$OUT/api.json" -w "%{http_code}" "https://tranco-list.eu/api/lists/date/$d"); [ "$code" = 200 ] && break; sleep 30; done
  id=$(sed -E 's/.*"list_id": "([A-Z0-9]+)".*/\1/' "$OUT/api.json"); sleep 8
  for t in 1 2 3 4 5; do code=$(curl -sS -L -o "$OUT/cur.csv" -w "%{http_code}" "https://tranco-list.eu/download/$id/1000000"); [ "$code" = 200 ] && break; sleep 30; done
  ts=$(date -u +%FT%TZ); sha=$(shasum -a 256 "$OUT/cur.csv" | cut -c1-64); rows=$(wc -l < "$OUT/cur.csv" | tr -d ' ')
  cut -d, -f2 "$OUT/cur.csv" | tr -d '\r' | sort > "$OUT/cur.sorted"
  if [ -n "$prev" ]; then new=$(comm -23 "$OUT/cur.sorted" "$OUT/prev.sorted" | wc -l | tr -d ' '); share=$(echo "scale=6; 100*$new/$rows" | bc); else new=NA; share=NA; fi
  echo -e "$d\t$id\t$ts\t$sha\t$rows\t$new\t$share" >> "$LOG"
  mv "$OUT/cur.sorted" "$OUT/prev.sorted"; prev=1; sleep 8
  d=$(date -j -v+1d -f %F "$d" +%F)
done
echo DONE >> "$LOG"
