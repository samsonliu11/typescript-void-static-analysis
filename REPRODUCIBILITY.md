# Reproducing the results

This file has the setup, the commands and the durations of all steps. The
[README](README.md#reproduction) maps the experiments to the research questions.
Section numbers are those of version 1.2.0 of the report.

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
- TeX Live only for the PDF editions; see [BUILD.md](BUILD.md).

## Setup

The five milestones are tags of the author's fork, which also contains the
baseline commit and, on the branch `feat/advanced-void-analysis`, the commits made
after the review:

```bash
git clone https://github.com/samsonliu11/typescript-eslint.git
```

```bash
cd typescript-eslint && git checkout --detach 7e62194e0f5b3c62c510092b26286acbb96424b5 && pnpm install && pnpm run build
```

Check out exactly this commit. The builds do not depend on it, but the
`sources` corpus and the installed dependency versions do.

Then set two variables, from the root of this repository. All commands are for Bash; zsh
does not split `$RUN` into words:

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
| Build the eleven variants of release 1.0.0 | `$S/build-variants.sh baseline v1.0.0 v1.1.0 v1.2.0 v1.3.0 v2.0.0 v2.0.0-restfix v2.0.0-ctorfix v2.0.0-usesitefix v2.0.0-allfixes v2.0.0-counters` | 7.3 | 2 min 27 s |
| Correctness suite | `$RUN $S/correctness.mts results/raw/correctness $ALL` | 8.1 | 1 min 27 s |
| Tuple rest shapes (D1) | `$RUN $S/tuple-rest.mts results/raw/correctness/tuple-rest.json $ALL` | 10.2.1 | 48 s |
| Omission of `void` arguments, three compilers | `$S/void-omission.sh` | 10.2.3 | 14 s |
| Real code: library declarations | `$RUN $S/realworld.mts libs $ALL results/raw/realworld/libs.json` | 8.2 | 2 min 42 s |
| Real code: installed packages | `$RUN $S/realworld.mts packages $ALL results/raw/realworld/packages.json` | 8.2 | 11 min 46 s |
| Real code: project sources | `$RUN $S/realworld.mts sources $ALL results/raw/realworld/sources.json` | 8.2 | 8 min 21 s |
| The rule's own tests | `$RUN $S/realworld.mts tests $ALL results/raw/realworld/tests.json` | 8.3.1 | 15 min 27 s |
| Compiler witnesses | `$RUN $S/witnesses.mts results/raw/realworld/witnesses.json` | 7.5 | 1 min 55 s |
| Symptoms from the review | `$RUN $S/review-symptoms.mts tsc,baseline,v2.0.0,v2.0.0-allfixes results/raw/review/review-symptoms.json` | 8.4.1 | 9 min 36 s |
| D2 in `no-unnecessary-type-arguments` | `$RUN experiments/regression/constructor-type-parameters/unnecessary-type-arguments.mts baseline,v2.0.0,v2.0.0-ctorfix` | 10.2.2 | seconds |
| Examples of Figures 4 and 6 | `$RUN $S/explain-uses.mts v2.0.0 experiments/datasets/explain-figure-examples.ts` and `$RUN $S/trace-figure5.mts` | 5.4, 5.6 | 10 s |

The crash of review case R5a depends on the size of the stack.
`$S/r5-stack-size.sh` runs it with four sizes, and
`$RUN $S/r5-iterative-probe.mts 3000` walks the same type without recursion.

### After the review (`bd0fe74d3`)

These steps evaluate `bd0fe74d3` and write to `results/raw/post-review`, beside the
results of release 1.0.0. The durations are those of the validation rerun for
release 1.1.0, with four steps at a time and load averages between 12 and 54.

```bash
export P=results/raw/post-review POST=baseline,v2.0.0,v2.0.0-allfixes,bd0fe74d3
```

| Step | Command | Report | Duration |
| --- | --- | --- | ---: |
| Build the variants | `$S/build-variants.sh baseline v2.0.0 v2.0.0-allfixes 83ae94a0b 502bc0524 bd0fe74d3 bd0fe74d3-budget` | 7.3 | 1 min 0 s |
| Correctness suite | `$RUN $S/correctness.mts $P/correctness $POST` | 8.1 | 13 s |
| Tuple rest shapes | `$RUN $S/tuple-rest.mts $P/correctness/tuple-rest.json $POST` | 10.2.1 | 12 s |
| The 15 cases of the review | `$RUN $S/review-symptoms.mts tsc,baseline,v2.0.0,bd0fe74d3 $P/review/review-symptoms.json` | 8.4.1 | 4 min 6 s |
| Probes | `$RUN $S/post-review-probes.mts baseline,v2.0.0,bd0fe74d3 $P/review/probes.json` | 8.4.2 | 12 s |
| Real code | `$RUN $S/realworld.mts <corpus> $POST $P/realworld/<corpus>.json` for `libs`, `packages`, `sources` and `tests` | 8.2 | 27 s, 1 min 52 s, 1 min 38 s, 4 min 29 s |
| Three designs for RV5 | `$RUN $S/bound-designs.mts $P/budget/designs.json` | 8.7.2 | 10 s |
| Boundary of the budget | `$RUN $S/budget-boundary.mts $P/budget/boundary.json` | 8.7.2 | 40 s |
| Reach of the corrected code | `$S/budget-usage.sh $P/budget/usage.json` | 8.2 | 5 min 9 s |

`83ae94a0b`, `502bc0524` and `v2.0.0` overflow the stack on some of these programs;
that is a result, not an error of the scripts.

### Later revisions (`fc90becff`)

These steps evaluate an earlier commit of the pull request. They write to
`results/raw/subsequent-revisions`. The durations are those of the validation rerun for
version 1.2.0, with two steps at a time and load averages between 199 and 517. They
include the shared and the selective limit.

**What cannot be reproduced.** The recorded results also contain two local variants,
`fc90becff-shared` (shared limit) and `fc90becff-selective` (selective limit). The
results on classes with many members also contain `fc90becff-member-selective`
(selective member limit) and ten rejected designs, `design-*`. Their source is not published. Their results can be read and recomputed from
the raw files, but the builds cannot be repeated. `build-variants.sh` skips them with a
message, and the summary scripts and `compare-results.py` then cover the published
builds only.

**The submitted candidate.** The member limit is recorded as `fc90becff-member`, the local commit
`a30589dd9`. It is published as `cbd1deb0a` with the same source tree, so its decisions can be
repeated; see [below](#submitted-candidate).

```bash
export P=results/raw/subsequent-revisions NEXT=v2.0.0,bd0fe74d3,fc90becff
```

| Step | Command | Report | Duration |
| --- | --- | --- | ---: |
| Build the variants | `$S/build-variants.sh baseline v2.0.0 bd0fe74d3 fc90becff` | 7.3 | 5 min 56 s, with two earlier builds |
| Correctness suite | `$RUN $S/correctness.mts $P/correctness $NEXT` | 8.1 | 1 min 52 s |
| Tuple rest shapes | `$RUN $S/tuple-rest.mts $P/correctness/tuple-rest.json $NEXT` | 10.2.1 | 30 s |
| The 15 cases of the review | `$RUN $S/review-symptoms.mts tsc,$NEXT $P/review/review-symptoms.json` | 8.4.1 | 25 min 9 s |
| Probes | `$RUN $S/post-review-probes.mts $NEXT $P/review/probes.json` | 8.4.2 | 49 s |
| Real code | `$RUN $S/realworld.mts <corpus> $NEXT $P/realworld/<corpus>.json` for `libs`, `packages`, `sources` and `tests` | 8.2, 8.3.1 | 3 min 21 s, 9 min 18 s, 5 min 36 s, 18 min 42 s |
| Class fields, finite and endless types | `$RUN $S/subsequent-revisions.mts cases $NEXT $P/cases.json` | 8.4.3 | 6 min 58 s |
| Deeply nested calls, in new processes | `$RUN $S/subsequent-revisions.mts depth v2.0.0,bd0fe74d3,fc90becff $P/depth.json` | 10.5 | 6 min 57 s |
| Cost of one lint (timed) | `$RUN --expose-gc --max-semi-space-size=512 $S/subsequent-revisions.mts cost ${NEXT#*,} $P/cost-idle.json` | 8.7.3 | 1 min 21 s |

v2.0.0 does not end on the endless types: it overflows the stack or exhausts a heap
limited to 1,024 MB in a process of its own. That is a result, not an error of the
script. The cost was measured on the idle machine, with the local builds; its first run
under load is kept in `cost.json`.

The tests of the two rules at `fc90becff` ran on the three parser backends in 1 min 41 s.
`backends.sh` writes to `results/raw/backends`; the recorded files of this commit are in
`$P/backends`:

```bash
$S/backends.sh 1 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8
```

### Classes with many members

These steps write to `results/raw/many-members`. The decisions and the numbers of types
are the same in every run, except where a decision is given up after a time limit
(`not finished`). This happens only for the rejected design `design-by-printed-type`; it was
recorded with `VOID_DECISION_LIMIT_MS=300000`, and which of its programs finish depends on the
machine. On an idle machine, the instructions of a build differ by up
to 0.4 billion between runs. Measure the cost only there: under heavy load, the same
lints took 12 to 111 times as long (`$M/under-load`). The durations are those of a run of
the two published builds on the idle machine, one step at a time.
`fc90becff-limit-5000` judges the random classes. It is `fc90becff` with
[one changed number](experiments/regression/limit-5000.patch).

```bash
export M=results/raw/many-members MEMBERS=bd0fe74d3,fc90becff
```

| Step | Command | Report | Duration |
| --- | --- | --- | ---: |
| Build the variants | `$S/build-variants.sh bd0fe74d3 fc90becff fc90becff-limit-5000` | 7.3 | 6 s |
| Decisions | `$RUN $S/many-members.mts decide $MEMBERS $M/decisions.json` | 8.7.4 | 30 s |
| Random classes, seeds 1 to 6 | `$RUN $S/many-members.mts random $MEMBERS $M/random-<seed>.json <seed> 200` | 8.7.4 | 37 s in total |
| Types needed by real classes | `$RUN $S/real-class-types.mts $M/real-class-types.json` | 8.7.4 | 9 s |
| Cost of one lint | `$RUN $S/many-members.mts cost $MEMBERS $M/cost.json 3 O1,O2,O3,O4,B1000.1,B1000.11,A7,A14,A15,A16,A17,A18,A19,A20,S1,S2,S3,S4` | 8.7.4 | 3 min 36 s |
| Memory of one lint | `$RUN $S/many-members.mts memory $MEMBERS $M/memory.json 3 A19,A20` | 8.7.4 | 23 s |

`$M/candidate` has the earlier datasets for the two member limits, with `bd0fe74d3` and `fc90becff` as
controls. Its corpus `sources` was read from the checkout at `a30589dd9` and not at `7e62194e0`, so it
has 993 files instead of 976; the four occurrences and the reports on them are the same as in
`results/raw/subsequent-revisions`. The review cases need a longer time limit on a machine under load, for example
`VOID_TIMEOUT_MS=900000`. `$M/earlier-round` has figures of an earlier round of the author's, among them
the single runs that Section 8.7.4 marks as such.

<a id="submitted-candidate"></a>

### The submitted candidate (`cbd1deb0a`)

These steps build the public commit and repeat what is recorded for `fc90becff-member`.
On 2026-12-25 they took 2 min 19 s, six at a time, and no decision differed
(`evidence/validation/1.2.0/submitted-candidate`).

```bash
export N=$VOID_WORK/submitted-candidate SUBMITTED=fc90becff,cbd1deb0a; mkdir -p $N
```

| Step | Command | Recorded in |
| --- | --- | --- |
| Build the variants | `$S/build-variants.sh fc90becff cbd1deb0a fc90becff-limit-5000` | |
| Decisions | `$RUN $S/many-members.mts decide $SUBMITTED $N/decisions.json` | `$M/decisions.json` |
| Random classes, seeds 1 to 6 | `$RUN $S/many-members.mts random $SUBMITTED $N/random-<seed>.json <seed> 200` | `$M/random-<seed>.json` |
| Correctness suite | `$RUN $S/correctness.mts $N/correctness $SUBMITTED` | `$M/candidate/correctness` |
| Fields and inferred types | `$RUN $S/subsequent-revisions.mts cases $SUBMITTED $N/cases.json` | `$M/candidate/cases.json` |
| The 15 cases of the review | `$RUN $S/review-symptoms.mts $SUBMITTED $N/review-symptoms.json` | `$M/candidate/review` |
| Probes | `$RUN $S/post-review-probes.mts $SUBMITTED $N/probes.json` | `$M/candidate/review` |

`results/raw/final-comparison` has the programs and decisions of the final comparison. Its
scripts are not included, because they also build the unpublished selective member limit.

### Search counters

The counters of the search (Sections 6.6 and 8.5) and the numbers of reports in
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
design; they encode the behavior that the correction changes (Section 10.2.3).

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
relations between builds measured in one suite. Table 35 of the report lists
the load averages of the recorded run; experiment J ran while the load average
rose from 3.6 to 13.3 (Section 8.3.2).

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

```bash
python3 $S/summarize-post-review.py && python3 $S/summarize-post-review-ci.py
```

```bash
python3 $S/summarize-subsequent-revisions.py
```

`summarize-post-review.py` stops if the baseline, v2.0.0 or v2.0.0-allfixes give
another result than in release 1.0.0.

[BUILD.md](BUILD.md) continues with the figures, tables and the report.

## Comparing a rerun

```bash
python3 scripts/compare-results.py <recorded>/results/raw <rerun>/results/raw
```

This compares every outcome, and of the benchmarks the counters and the numbers
of reports. It ignores durations and stack traces.

## The validation reruns

For version 1.2.0, the deterministic steps for the later revisions, the correctness
suite with all ten earlier builds and the omission of `void` arguments were repeated
from new builds in an empty directory on 2026-12-24. All 17 steps ended with exit status
0, the 11 result files have the same outcomes as the recorded ones, and the printed
results of `void-omission.sh` and `explain-uses.mts` are the same.
[evidence/validation/1.2.0](evidence/validation/1.2.0) has the exit status and duration
of every step and the comparison. Not repeated: the timed experiments, the prototype
corrections, the backends and a fresh installation of typescript-eslint.

The steps for classes with many members were repeated on 2026-12-25 with new builds of
`bd0fe74d3`, `fc90becff` and `fc90becff-limit-5000`, without any local variant. The new
builds are byte-identical to the measured ones, every decision and every number of types
is the same, and the instructions agree within 0.1 billion.
[evidence/validation/1.2.0/many-members](evidence/validation/1.2.0/many-members) has the
durations and the comparison.

For release 1.1.0, the steps for `bd0fe74d3` were repeated from new builds in an
empty directory on 2026-12-23. Every outcome was the same, although the checkout had
newer versions of ESLint and the parser by then.
[evidence/validation/1.1.0](evidence/validation/1.1.0/README.md) has the details.

Before release 1.0.0, the deterministic experiments were repeated from new builds
in an empty directory on 2026-12-23. Every outcome was the same.
[evidence/validation](evidence/validation/README.md) has the durations, the
comparison and the list of what was not repeated, above all the timings and a
fresh installation of typescript-eslint.

## Evidence from GitHub

The files in `evidence/github/raw` were fetched with GitHub's read-only API on
2026-12-20 and from 2026-12-23 to 2026-12-25. The pull request changes with time, so a new fetch
gives other data; the report describes the saved state.
