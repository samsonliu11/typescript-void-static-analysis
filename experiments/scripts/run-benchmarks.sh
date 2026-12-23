#!/usr/bin/env bash
# Runs the timed experiments of report Chapter 10 one after another, and
# writes their raw results to results/raw/benchmarks. Run it on an otherwise
# idle machine. The load average and the thermal state (pmset -g therm) are
# appended to machine-state.log before and after every suite, and bench.mts
# also records them in its output.
#
# Usage: TSESLINT_REPO=... VOID_WORK=... run-benchmarks.sh [suite...]
# Suites: synthetic syntax depth graph shared files options realistic coldstart memory
# The variants must have been built by build-variants.sh.
set -euo pipefail
: "${TSESLINT_REPO:?}" "${VOID_WORK:?}"
here=$(cd "$(dirname "$0")" && pwd)
out=$(cd "$here/../.." && pwd)/results/raw/benchmarks
mkdir -p "$out"
cd "$here"

milestones=baseline,v1.0.0,v1.1.0,v1.2.0,v1.3.0,v2.0.0
run() {
  local suite=$1 warmup=$2 iterations=$3 specs=$4
  echo "== $suite ($warmup warm-up + $iterations measured iterations) $(date -u +%FT%TZ)"
  node --expose-gc --no-warnings --experimental-strip-types bench.mts "$suite" "$warmup" "$iterations" "$specs" "$out/$suite.json"
}

# Load average and thermal state, appended to machine-state.log.
machine_state() {
  {
    echo "$1 $(date -u +%FT%TZ) load: $(sysctl -n vm.loadavg 2>/dev/null)"
    pmset -g therm 2>/dev/null | grep -E 'CPU_Speed_Limit|CPU_Scheduler_Limit|warning level' | sed 's/^/  /'
  } >> "$out/machine-state.log"
}

suites=("$@")
[ ${#suites[@]} -gt 0 ] || suites=(synthetic syntax depth graph shared files options realistic coldstart memory)
for suite in "${suites[@]}"; do
  machine_state "before $suite"
  case $suite in
    # A (baseline vs final), B (milestones), and the cost of the corrections.
    synthetic) run synthetic 2 15 "$milestones,v2.0.0-allfixes" ;;
    # C: without type information, and with the deprecated syntactic option.
    syntax) run syntax 2 15 "baseline,v2.0.0,v2.0.0:untyped,v2.0.0#deprecated-false" ;;
    # E: nesting depth.
    depth) run depth 2 15 "baseline,v1.3.0,v2.0.0,v2.0.0:untyped" ;;
    # F: chains, cycles and the hub graph of Section 9.6.
    graph) run graph 1 7 "baseline,v1.0.0,v1.1.0,v1.2.0,v1.3.0,v2.0.0" ;;
    # G: declarations shared by many files.
    shared) run shared 2 15 "baseline,v1.3.0,v2.0.0" ;;
    # H: one program for all files vs a program per file.
    files) run files 2 15 "baseline,v2.0.0,v2.0.0:untyped" ;;
    # K: options and allowlists.
    options) run options 2 15 "baseline,v2.0.0,v2.0.0#allow-1-name,v2.0.0#allow-40-names,v2.0.0#allow-40-file,v2.0.0#allow-lib-promise,v2.0.0#this-parameter,v2.0.0#deprecated-false,v2.0.0#deprecated-list" ;;
    # I: A on real code: the eslint-plugin sources, in one program.
    realistic) run realistic 1 7 "baseline,v1.3.0,v2.0.0,v2.0.0:untyped,v2.0.0-allfixes" ;;
    # D: the first lint of a new process.
    coldstart)
      echo "== coldstart $(date -u +%FT%TZ)"
      node --no-warnings --experimental-strip-types coldstart.mts 15 calls,lib-types,multi-file "baseline,v1.3.0,v2.0.0,v2.0.0-allfixes" "$out/coldstart.json"
      ;;
    # Section 9.3: whether the program caches are released with their program.
    memory)
      for scenario in multi-file lib-types deep-chain-negative; do
        echo "== memory $scenario $(date -u +%FT%TZ)"
        node --expose-gc --no-warnings --experimental-strip-types memory-release.mts 10 "$scenario" "$milestones" "$out/memory-$scenario.json"
      done
      ;;
    *) echo "unknown suite $suite" >&2; exit 2 ;;
  esac
  machine_state "after $suite"
done
