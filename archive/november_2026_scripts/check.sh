#!/bin/bash
# check.sh DIR LABEL URL  -> appends "utc  label  final_http  bytes  final_url  url" to DIR/log.tsv, saves body as DIR/LABEL.body
D="$1"; L="$2"; U="$3"; t=$(date -u +%FT%TZ)
r=$(curl -sS -L --max-time 60 -A "Mozilla/5.0 (research-replication; availability-check)" -o "$D/$L.body" -w "%{http_code}\t%{size_download}\t%{url_effective}" "$U" 2>&1 | tr '\n' ' ')
echo -e "$t\t$L\t$r\t$U" | tee -a "$D/log.tsv"
