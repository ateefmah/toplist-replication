#!/bin/bash
# fetch.sh STAGE  -- download the public inputs into $DATA (default ./data). Every download is logged
# (URL, UTC time, bytes, SHA-256) to $DATA/fetch_log.tsv. Nothing here contacts a domain *from* a list:
# only list distributors, archives and dataset hosts (see README, "Measurement ethics").
#
# Stages:
#   tranco     the 9 archived Tranco lists in config/tranco_lists.tsv
#   wayback    the Umbrella / Majestic / iptoasn captures in config/wayback_captures.tsv
#   aux        the Crimson scam dataset (pinned commit) and the six papers
#   openintel  the OpenINTEL top-list DNS days in config/openintel_days.tsv
#              (requires OPENINTEL_TERMS_ACCEPTED=yes: read https://openintel.nl/download/terms/ first)
#   frozen     today's Tranco / Umbrella / Majestic lists, with headers, for a NEW freeze
#   daily      consecutive daily Tranco lists: DAILY_START and DAILY_END (YYYY-MM-DD) required
set -u
ROOT=$(cd "$(dirname "$0")/.." && pwd)
DATA=${DATA:-$ROOT/data}
LOG="$DATA/fetch_log.tsv"
mkdir -p "$DATA/lists" "$DATA/wayback" "$DATA/openintel" "$DATA/aux" "$DATA/papers"
[ -f "$LOG" ] || printf 'utc\tfile\tbytes\tsha256\turl\n' > "$LOG"

log() { # file url
  printf '%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$(basename "$1")" "$(stat -f %z "$1" 2>/dev/null || stat -c %s "$1")" \
    "$(shasum -a 256 "$1" | cut -c1-64)" "$2" >> "$LOG"
}
get() { # out url  -- retries on 429/5xx, fails loudly
  for t in 1 2 3 4 5 6; do
    code=$(curl -sS -L -o "$1" -w '%{http_code}' "$2")
    [ "$code" = 200 ] && { log "$1" "$2"; return 0; }
    echo "  HTTP $code for $2, retry $t" >&2; sleep $((t * 15))
  done
  echo "FAILED: $2" >&2; return 1
}

stage_tranco() {
  tail -n +2 "$ROOT/config/tranco_lists.tsv" | while IFS=$'\t' read -r id date providers; do
    out="$DATA/lists/tranco_$id.csv"
    [ -s "$out" ] && { echo "have $id"; continue; }
    echo "Tranco $id ($date)"; get "$out" "https://tranco-list.eu/download/$id/1000000"; sleep 10
  done
}

stage_wayback() {
  tail -n +2 "$ROOT/config/wayback_captures.tsv" | while IFS=$'\t' read -r name date url; do
    out="$DATA/wayback/$name"
    [ -s "$out" ] && { echo "have $name"; continue; }
    echo "Wayback $name ($date)"; get "$out" "$url" || continue
    case "$name" in
      *.csv) if file "$out" | grep -q gzip; then gunzip -c "$out" > "$out.tmp" && mv "$out.tmp" "$out"; log "$out" "$url (gunzipped)"; fi ;;
      *.zip) mkdir -p "${out%.zip}" && unzip -o -q "$out" -d "${out%.zip}" ;;
    esac
    sleep 3
  done
}

stage_aux() {
  get "$DATA/aux/crimson_data.json" \
    "https://raw.githubusercontent.com/pragseclab/Crimson/b040e2def08ea26058ef9da752b72fa4a5238987/data/data.json"
  get "$DATA/papers/babylon_www25.pdf" "https://securitee.org/files/crimson_www2025.pdf"
  get "$DATA/papers/weakdh_ccs15.pdf" "https://weakdh.org/imperfect-forward-secrecy-ccs15.pdf"
  get "$DATA/papers/tranco_ndss19.pdf" "https://tranco-list.eu/assets/tranco-ndss19.pdf"
  get "$DATA/papers/gfwatch_sec21.pdf" "https://www.usenix.org/system/files/sec21-hoang.pdf"
  get "$DATA/papers/heartbleed_imc14.pdf" "https://conferences2.sigcomm.org/imc/2014/papers/p489.pdf"
  get "$DATA/papers/carlini_sp24.pdf" "https://arxiv.org/pdf/2302.10149"
}

stage_openintel() {
  if [ "${OPENINTEL_TERMS_ACCEPTED:-}" != yes ]; then
    echo "OpenINTEL data is CC BY-NC-SA 4.0 with attribution/citation terms. Read https://openintel.nl/download/terms/"
    echo "then re-run with OPENINTEL_TERMS_ACCEPTED=yes"; return 1
  fi
  tail -n +2 "$ROOT/config/openintel_days.tsv" | while IFS=$'\t' read -r tag src y m d paired; do
    out="$DATA/openintel/$tag.parquet"
    prefix="fdns/basis=toplist/source=$src/year=$y/month=$m/day=$d/"
    curl -sS "https://object.openintel.nl/openintel-public?prefix=$prefix" > "$DATA/openintel/_list.xml"
    key=$(grep -o '<Key>[^<]*</Key>' "$DATA/openintel/_list.xml" | head -1 | sed 's/<[^>]*>//g')
    want=$(grep -o '<Size>[^<]*</Size>' "$DATA/openintel/_list.xml" | head -1 | sed 's/<[^>]*>//g')
    url="https://object.openintel.nl/openintel-public/$key"
    n=0; got=$(stat -f %z "$out" 2>/dev/null || echo 0)
    echo "OpenINTEL $tag: want $want bytes"
    # the object store drops long transfers: resume until the size matches the listing
    while [ "$got" != "$want" ] && [ $n -lt 25 ]; do
      n=$((n + 1)); curl -sS --retry 5 --retry-delay 5 -C - -o "$out" "$url"
      got=$(stat -f %z "$out" 2>/dev/null || echo 0); sleep 2
    done
    if [ "$got" = "$want" ]; then log "$out" "$url"; else echo "INCOMPLETE $tag ($got/$want)" >&2; fi
  done
}

stage_frozen() {
  day=$(date -u +%F); d="$DATA/lists/frozen_$day"; mkdir -p "$d"
  curl -sS https://tranco-list.eu/top-1m-id > "$d/tranco_id.txt"
  for pair in "tranco.zip https://tranco-list.eu/top-1m.csv.zip" \
              "umbrella.zip https://s3-us-west-1.amazonaws.com/umbrella-static/top-1m.csv.zip" \
              "majestic.csv https://downloads.majestic.com/majestic_million.csv"; do
    set -- $pair
    curl -sS -L -D "$d/$1.headers" -o "$d/$1" "$2" && log "$d/$1" "$2"
  done
  echo "Frozen into $d (Tranco ID $(cat "$d/tranco_id.txt")). Keep these files: the URLs change daily."
}

stage_daily() {
  : "${DAILY_START:?set DAILY_START}" "${DAILY_END:?set DAILY_END}"
  bash "$ROOT/pipeline/tranco_daily.sh" "$DATA/tranco_daily" "$DAILY_START" "$DAILY_END"
}

case "${1:-}" in
  tranco|wayback|aux|openintel|frozen|daily) "stage_$1" ;;
  all) stage_tranco; stage_wayback; stage_aux; stage_openintel ;;
  *) echo "usage: $0 {tranco|wayback|aux|openintel|frozen|daily|all}"; exit 2 ;;
esac
