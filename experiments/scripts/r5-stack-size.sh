#!/bin/sh
# Report Section 11.7, R5: runs review case R5a on the v2.0.0 build with
# several V8 stack sizes (--stack-size, in KiB) and records the outcome and
# the wall time of each run. Requires TSESLINT_REPO and VOID_WORK (see
# experiments/scripts/lib/harness.mts) and the built variants.
# Usage: sh experiments/scripts/r5-stack-size.sh > results/raw/review/r5-stack-size.txt
set -eu
here=$(cd "$(dirname "$0")" && pwd)
echo "# $(date -u +%FT%TZ) node $(node --version); load: $(uptime | sed 's/.*load averages*: //')"
for size in 400 984 2000 3800; do
  start=$(perl -MTime::HiRes=time -e 'printf "%.3f", time')
  out=$(node --no-warnings --stack-size=$size --experimental-strip-types \
    "$here/review-symptoms.mts" --case R5a v2.0.0 2>&1 || true)
  end=$(perl -MTime::HiRes=time -e 'printf "%.3f", time')
  if printf '%s' "$out" | grep -q 'Maximum call stack size exceeded'; then outcome='stack overflow'; else outcome=$(printf '%s' "$out" | head -c 200); fi
  printf 'stack-size %s KiB: %s, %.2f s\n' "$size" "$outcome" "$(echo "$end - $start" | bc)"
done
echo "# $(date -u +%FT%TZ) load: $(uptime | sed 's/.*load averages*: //')"
