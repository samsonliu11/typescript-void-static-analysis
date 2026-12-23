#!/usr/bin/env bash
# Report Chapter 12: indexes the real-world occurrences (occurrence-index.mts)
# into $VOID_WORK, then writes results/processed/realworld-occurrences.csv and
# results/summaries/realworld.{md,json} (summarize-realworld.py).
#
# Usage: TSESLINT_REPO=... VOID_WORK=... summarize-realworld.sh
set -euo pipefail
: "${TSESLINT_REPO:?}" "${VOID_WORK:?}"
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../.." && pwd)
mkdir -p "$VOID_WORK"
for corpus in sources libs packages; do
  node --no-warnings --experimental-strip-types "$here/occurrence-index.mts" \
    "$root/results/raw/realworld/$corpus.json" "$VOID_WORK/indexed-$corpus.json"
done
python3 "$here/summarize-realworld.py" "$root/results/raw/realworld" "$VOID_WORK" "$root/results"
