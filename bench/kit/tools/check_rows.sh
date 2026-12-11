#!/usr/bin/env bash
# check_rows.sh <dir> - fail if any *.jsonl under <dir> still carries a home path, an IPv4 address,
# a GPU serial, a tailnet name or a PCI address. Run scrub_rows.py first; this only checks.
set -euo pipefail
d=${1:?usage: check_rows.sh <dir>}
pat='/home/|/srv/|/Users/|GPU-[0-9a-fA-F]{8}|(^|[^0-9.])[0-9]{1,3}(\.[0-9]{1,3}){3}([^0-9.]|$)|\.ts\.net|[0-9a-fA-F]{4}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}\.[0-7]'
if grep -rnEo --include='*.jsonl' "$pat" "$d" | cut -c1-120; then echo "FAIL: identifiers found"; exit 1; fi
echo "ok: no identifiers in $d"
