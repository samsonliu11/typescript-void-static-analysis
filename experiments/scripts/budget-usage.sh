#!/usr/bin/env bash
# Counts which of the code corrected after the review the experiments reach,
# and how much of the budget of 50 they use (report Section 14.7). It runs the
# counting build bd0fe74d3-budget over the correctness suite, the four corpora
# and the probes, three at a time, and merges the counters into <out.json>.
#
# Usage: TSESLINT_REPO=<checkout> VOID_WORK=<scratch dir> budget-usage.sh <out.json>
# SOURCES_REPO: a tree of the checkout at 7e62194e0 for the corpus `sources`,
# if the checkout itself is at another commit.
set -euo pipefail
: "${TSESLINT_REPO:?see REPRODUCIBILITY.md}" "${VOID_WORK:?see REPRODUCIBILITY.md}"
here=$(cd "$(dirname "$0")" && pwd)
export here TMP_USAGE=$VOID_WORK/budget-usage SOURCES_REPO=${SOURCES_REPO:-$TSESLINT_REPO} BUILD=bd0fe74d3-budget
mkdir -p "$TMP_USAGE"
rm -f "$TMP_USAGE"/*.counters.json
one() {
  local name=$1 repo=$TSESLINT_REPO out=$TMP_USAGE/$1.json
  local -a command
  case $name in
    suite) command=("$here/correctness.mts" "$TMP_USAGE/suite" "$BUILD") ;;
    probes) command=("$here/post-review-probes.mts" "$BUILD" "$out") ;;
    sources) repo=$SOURCES_REPO; command=("$here/realworld.mts" "$name" "$BUILD" "$out") ;;
    *) command=("$here/realworld.mts" "$name" "$BUILD" "$out") ;;
  esac
  TSESLINT_REPO=$repo VOID_BUDGET_OUT=$TMP_USAGE/$name.counters.json node --no-warnings --experimental-strip-types \
    --require "$here/lib/budget-counters-on-exit.cjs" "${command[@]}" > "$TMP_USAGE/$name.log" 2>&1
}
export -f one
printf '%s\n' tests packages sources suite libs probes | xargs -n1 -P3 bash -c 'one "$0"'
python3 - "$TMP_USAGE" "$1" <<'P'
import json, pathlib, sys
names = ['suite', 'sources', 'libs', 'packages', 'tests', 'probes']
merged = {n: json.loads((pathlib.Path(sys.argv[1]) / f'{n}.counters.json').read_text()) for n in names}
pathlib.Path(sys.argv[2]).write_text(json.dumps(merged, indent=1) + '\n')
for n, c in merged.items():
    print(n, c)
P
