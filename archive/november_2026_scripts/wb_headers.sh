#!/bin/bash
# wb_headers.sh MAPFILE OUT  -- MAPFILE lines: "<local file> <wayback id_ url>". Records archived origin headers.
MAP="$1"; OUT="$2"
printf 'file\twayback_url\tHEAD_utc\tx-archive-orig-last-modified\tx-archive-orig-etag\n' > "$OUT"
while read -r f url; do
  t=$(date -u +%FT%TZ)
  curl -sSI "$url" > /tmp/_wbh.txt
  lm=$(grep -i '^x-archive-orig-last-modified' /tmp/_wbh.txt | cut -d' ' -f2- | tr -d '\r')
  et=$(grep -i '^x-archive-orig-etag' /tmp/_wbh.txt | cut -d' ' -f2- | tr -d '\r')
  printf '%s\t%s\t%s\t%s\t%s\n' "$f" "$url" "$t" "${lm:-none}" "${et:-none}" >> "$OUT"
  sleep 1
done < "$MAP"
