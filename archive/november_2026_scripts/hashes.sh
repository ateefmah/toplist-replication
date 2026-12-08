#!/bin/bash
# hashes.sh LISTS_DIR WB_DIR OUT -- sha256, md5, bytes, data rows, mtime(UTC) for every list file used.
L="$1"; W="$2"; OUT="$3"
printf 'file\tsha256\tmd5\tbytes\tdata_rows\tlocal_mtime_utc\n' > "$OUT"
for f in "$L"/tranco.zip "$L"/umbrella.zip "$L"/majestic.csv "$L"/tranco_*.csv "$W"/umb_*.zip "$W"/maj_*.csv; do
  [ -f "$f" ] || continue
  sha=$(shasum -a 256 "$f" | cut -c1-64)
  m=$(md5 -q "$f")
  b=$(stat -f %z "$f")
  case "$f" in
    *.zip) rows=$(unzip -p "$f" | wc -l | tr -d ' ') ;;
    *majestic*|*maj_*) rows=$(( $(wc -l < "$f") - 1 )) ;;
    *) rows=$(wc -l < "$f" | tr -d ' ') ;;
  esac
  mt=$(TZ=UTC stat -f %Sm -t %FT%TZ "$f")
  printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$(basename "$f")" "$sha" "$m" "$b" "$rows" "$mt" >> "$OUT"
done
