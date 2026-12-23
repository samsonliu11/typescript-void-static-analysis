# Reproducing the results

The scripts read a typescript-eslint checkout and never write to it: every
build of the rule comes from `git archive` at a fixed commit. Everything they
produce goes to this repository or to a scratch directory.

## What you need

- About 2 GB of free disk space: 1.1 GB for the checkout with its
  dependencies, 0.1 GB for the builds.
- Node.js 25.9.0, or another version that supports
  `--experimental-strip-types`; pnpm; Git.
- Python 3 (3.12.9 was used), standard library only.
- Bash. All recorded results are from macOS 14.2.1 on an Intel Core i9-9880H
  with 16 GB of memory; the scripts were not tried on Linux.
- TeX Live only for the PDF; see [BUILD.md](BUILD.md).

## Setup

The five milestones are tags of the author's fork, which also contains the
baseline commit:

```bash
git clone https://github.com/samsonliu11/typescript-eslint.git
```

```bash
cd typescript-eslint && git checkout --detach 7e62194e0f5b3c62c510092b26286acbb96424b5 && pnpm install && pnpm run build
```

Check out exactly this commit. The builds do not depend on it, but the
`sources` corpus and the installed dependency versions do.

Then set two variables, from the root of this repository:

```bash
export TSESLINT_REPO=/path/to/typescript-eslint VOID_WORK=/path/to/empty/scratch
```

```bash
export RUN="node --no-warnings --experimental-strip-types" S=experiments/scripts ALL=baseline,v1.0.0,v1.1.0,v1.2.0,v1.3.0,v2.0.0,v2.0.0-restfix,v2.0.0-ctorfix,v2.0.0-usesitefix,v2.0.0-allfixes
```

The commands below overwrite the recorded files in `results/`. To keep them,
work in a copy, and compare the two at the end.

## Deterministic experiments

These give the same outcomes on every run. After the first one they do not
depend on each other and can run at the same time. The durations are those of
the validation rerun (see below), which ran three steps at a time on a machine
with a load average between 58 and 262 from other work; expect much less on an
idle one.

| Step | Command | Report | Duration |
| --- | --- | --- | ---: |
| Build the eleven variants | `$S/build-variants.sh` | 5.1 | 2 min 27 s |
| Correctness suite | `$RUN $S/correctness.mts results/raw/correctness $ALL` | 11.2 | 1 min 27 s |
| Tuple rest shapes (D1) | `$RUN $S/tuple-rest.mts results/raw/correctness/tuple-rest.json $ALL` | 11.3 | 48 s |
| Omission of `void` arguments, three compilers | `$S/void-omission.sh` | 11.5 | 14 s |
| Real code: library declarations | `$RUN $S/realworld.mts libs $ALL results/raw/realworld/libs.json` | 12 | 2 min 42 s |
| Real code: installed packages | `$RUN $S/realworld.mts packages $ALL results/raw/realworld/packages.json` | 12 | 11 min 46 s |
| Real code: project sources | `$RUN $S/realworld.mts sources $ALL results/raw/realworld/sources.json` | 12 | 8 min 21 s |
| The rule's own tests | `$RUN $S/realworld.mts tests $ALL results/raw/realworld/tests.json` | 12.5 | 15 min 27 s |
| Compiler witnesses | `$RUN $S/witnesses.mts results/raw/realworld/witnesses.json` | 12.2 | 1 min 55 s |
| Symptoms from the review | `$RUN $S/review-symptoms.mts tsc,baseline,v2.0.0,v2.0.0-allfixes results/raw/review/review-symptoms.json` | 11.7 | 9 min 36 s |
| D2 in `no-unnecessary-type-arguments` | `$RUN experiments/regression/constructor-type-parameters/unnecessary-type-arguments.mts baseline,v2.0.0,v2.0.0-ctorfix` | 11.4 | seconds |
| Examples of Figures 5 and 6 | `$RUN $S/explain-uses.mts v2.0.0 experiments/datasets/explain-figure-examples.ts` and `$RUN $S/trace-figure5.mts` | 7 | 10 s |

The crash of review case R5a depends on the size of the stack.
`$S/r5-stack-size.sh` runs it with four sizes, and
`$RUN $S/r5-iterative-probe.mts 3000` walks the same type without recursion.

### Search counters

The counters of the search (Sections 9.6 and 10.6) and the numbers of reports in
the benchmark scenarios are deterministic too, but `bench.mts` writes them with
the timings. To check only the counters, run a suite without warm-up, with one
iteration and with v2.0.0 alone; the timings of such a run mean nothing. For
example:

```bash
node --expose-gc --no-warnings --experimental-strip-types $S/bench.mts graph 0 1 v2.0.0 /path/to/rerun/results/raw/benchmarks/graph.json
```

### Prototype corrections

Each run copies the plugin at v2.0.0, applies the new tests and the
correction, and runs the tests on three parser backends, the type checker and
the formatter:

```bash
for d in tuple-rest constructor-type-parameters use-site-omission all-corrections; do experiments/regression/verify-correction.sh experiments/regression/$d; done
```

For `use-site-omission` and `all-corrections`, 11 existing tests fail by
design; they encode the behavior that the correction changes (Section 11.5).

## Timed experiments

```bash
$S/run-benchmarks.sh
```

This took 2 h 51 min (experiments A to I and K). Run it on a machine that does
nothing else. A suite can be run alone, for example
`$S/run-benchmarks.sh depth`. The backends of experiment J took 3 minutes:

```bash
$S/backends.sh 3 05c212380516fd1d20a0cbbbee95b5ae09e256f3 void-analysis-v2.0.0
```

Absolute times depend on the machine and its thermal state. Compare the
relations between builds measured in one suite. Table 23 of the report lists
the load averages of the recorded run; experiment J ran while the load average
rose from 3.6 to 13.3 (Section 5.6).

## Summaries, tables and figures

```bash
python3 $S/summarize-correctness.py results/raw/correctness/cases.json results/processed/correctness-matrix.csv results/summaries/correctness.md
```

```bash
$S/summarize-realworld.sh
```

```bash
python3 $S/summarize-benchmarks.py && python3 $S/summarize-ci.py
```

[BUILD.md](BUILD.md) continues with the figures, tables and the report.

## Comparing a rerun

```bash
python3 scripts/compare-results.py <recorded>/results/raw <rerun>/results/raw
```

This compares every outcome, and of the benchmarks the counters and the numbers
of reports. It ignores durations and stack traces.

## The validation rerun

Before the release, the deterministic experiments were repeated from new builds
in an empty directory on 2026-12-23. Every outcome was the same.
[evidence/validation](evidence/validation/README.md) has the durations, the
comparison and the list of what was not repeated, above all the timings and a
fresh installation of typescript-eslint.

## Evidence from GitHub

The files in `evidence/github/raw` were fetched with GitHub's read-only API on
2026-12-20 and 2026-12-23. The pull request changes with time, so a new fetch
gives other data; the report describes the saved state.
