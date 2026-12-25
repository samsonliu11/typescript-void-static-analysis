<h1 align="center">Type-Aware Static Analysis of Void Type Usage in TypeScript</h1>

<p align="center"><strong>Design, Implementation, and Empirical Evaluation</strong></p>

<p align="center">
  Samson Liu<br>
  Technical Report TR-VOID-13433 · Version 1.2.0 · December 25, 2026<br>
  Independent research
</p>

<p align="center">
  <a href="#technical-report">Technical Report</a> |
  <a href="report/technical-report.pdf">PDF</a> |
  <a href="https://github.com/samsonliu11/typescript-eslint/tree/feat/advanced-void-analysis/packages/eslint-plugin/src">Implementation</a> |
  <a href="#datasets">Dataset</a> |
  <a href="#evaluation">Evaluation</a> |
  <a href="#reproduction">Reproduction</a> |
  <a href="#downloads">Downloads</a> |
  <a href="#citation">Citation</a>
</p>

<p align="center">
  English |
  <a href="README.zh-CN.md">简体中文</a> |
  <a href="README.zh-TW.md">繁體中文</a>
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-blue"></a>
  <a href="https://github.com/samsonliu11/typescript-void-static-analysis/releases/tag/v1.2.0"><img alt="Release: v1.2.0" src="https://img.shields.io/badge/Release-v1.2.0-blue"></a>
  <a href="REPRODUCIBILITY.md"><img alt="Reproducibility: documented" src="https://img.shields.io/badge/Reproducibility-documented-blue"></a>
</p>

---

<a id="overview"></a>

## Overview

This repository contains a technical report on type-aware static analysis of `void` in TypeScript, together with the datasets, scripts, raw results and evidence on which the report is based.

**Problem.** `void` is meaningful as a return type and in few other places. The typescript-eslint rule [`no-invalid-void-type`](https://typescript-eslint.io/rules/no-invalid-void-type/) reports other uses. For a type argument such as `Container<void>`, the answer depends on how the declaration of `Container` uses its type parameter.

**Existing behavior.** The released rule judges type arguments by syntax alone and does not read that declaration. Two of its three decisions in the following program are wrong:

```ts
type Container<T> = { value: T }; // T is the type of stored data
type Callback<T> = () => T; // T is a return type
declare function create<T>(): T; // T is a return type

type A = Container<void>; // released rule: accepted    type-aware rule: reported
type B = Callback<void>; //  released rule: accepted    type-aware rule: accepted
create<void>(); //           released rule: reported    type-aware rule: accepted
```

**Motivation.** Issue [#8113](https://github.com/typescript-eslint/typescript-eslint/issues/8113) of typescript-eslint proposes to use type information instead. Pull request [#13433](https://github.com/typescript-eslint/typescript-eslint/pull/13433) implements the proposal.

**Scope.** The report describes the algorithm and evaluates its correctness, cost and remaining defects. It covers one lint rule and judges it against a reference semantics derived from the issue. The results describe the programs that were examined and do not extend to TypeScript code in general.

> [!IMPORTANT]
> Pull request #13433 was **open, under review and not merged** when it was last observed (2026-12-25T08:54:56Z). This is an independent report. It is not a publication of the typescript-eslint project, and no maintainer has accepted the design.

<a id="technical-report"></a>

## Technical Report

| | |
| --- | --- |
| Title | Type-Aware Static Analysis of Void Type Usage in TypeScript: Design, Implementation, and Empirical Evaluation |
| Author | Samson Liu ([@samsonliu11](https://github.com/samsonliu11)) |
| Identifier | TR-VOID-13433 |
| Version | 1.2.0, December 25, 2026 ([changes](CHANGELOG.md)) |
| English | [PDF](report/technical-report.pdf) (120 pages) · [online edition](report/technical-report.md) |
| Simplified Chinese | [PDF](report/technical-report.zh-CN.pdf) (120 pages) · [online edition](report/technical-report.zh-CN.md) |
| Traditional Chinese | [PDF](report/technical-report.zh-TW.pdf) (122 pages) · [online edition](report/technical-report.zh-TW.md) |
| Scope | the released rule, the proposal, the implementation, its evaluation and its remaining defects |
| Publication status | independent technical report, not peer reviewed; released as [v1.2.0](https://github.com/samsonliu11/typescript-void-static-analysis/releases/tag/v1.2.0) |

The English edition is authoritative. The Chinese editions are complete translations with the same sections, tables, figures and values.

<a id="research-questions"></a>

## Research Questions

The numbering is that of the report ([Section 1.3](report/technical-report.md#sec-rqs)).

| | Question | Report |
| --- | --- | --- |
| RQ1 | How did the original rule work? | [2.5](report/technical-report.md#sec-baseline) |
| RQ2 | Why is a syntactic decision insufficient for type arguments? | [2.5.3](report/technical-report.md#sec-baseline-limits), [8.1](report/technical-report.md#sec-suite-results) |
| RQ3 | Which changes to TypeScript shaped the problem? | [2.1](report/technical-report.md#sec-ts-types) to [2.3](report/technical-report.md#sec-generic-params) |
| RQ4 | Which problems did earlier contributors report, and what did they propose? | [2.6.1](report/technical-report.md#sec-history-issues) |
| RQ5 | What did #8113 ask for? | [2.6.2](report/technical-report.md#sec-history-8113), [13.2](report/technical-report.md#sec-objectives) |
| RQ6 | What does #13433 introduce, relative to the upstream baseline? | [6.1](report/technical-report.md#sec-architecture), [6.5](report/technical-report.md#sec-milestones) |
| RQ7 | How does the analysis decide, and what does it cost asymptotically? | [5](report/technical-report.md#sec-approach) |
| RQ8 | Which improvements can be measured, and how large are they? | [8.1](report/technical-report.md#sec-suite-results), [8.2](report/technical-report.md#sec-realworld), [8.4](report/technical-report.md#sec-adversarial), [8.7](report/technical-report.md#sec-variants-results) |
| RQ9 | What does the analysis cost in time and memory? | [8.5](report/technical-report.md#sec-experiments), [8.6](report/technical-report.md#sec-exp-memory), [9.4](report/technical-report.md#sec-computational-cost) |
| RQ10 | Where is it wrong or incomplete, and how could it be corrected? | [10](report/technical-report.md#sec-errors), [12](report/technical-report.md#sec-limitations) |

<a id="approach"></a>

## Approach

For each `void` type argument, the analysis finds the type parameter that receives it and determines how that type parameter is used. `void` is reported if no meaningful use is found.

![Modules of the implementation at v2.0.0](figures/generated/fig02-proposed-architecture.png)

- **Type parameter usage.** A use is meaningful if it gives `void` a meaning: a return type, an array or tuple element, the last required parameter of a function, or a `this` parameter ([Section 4.3](report/technical-report.md#sec-reference)).
- **Declaration analysis.** The uses of a type parameter are collected from the declarations of its owner. Written types are read first; types that the compiler infers are resolved only if the written types do not settle the question ([Section 5.2](report/technical-report.md#sec-arch-uses)).
- **Type parameter propagation.** A type parameter that is passed on to another declaration, as in `type Handler<T> = Box<T>`, is judged by the uses of the type parameter that receives it ([Section 5.3](report/technical-report.md#sec-propagation)).
- **Graph representation.** Type parameters are nodes, and passing one on is a directed edge. `void` is accepted if a node with a meaningful use is reachable ([Section 5.4](report/technical-report.md#sec-graph)).
- **Cycle handling.** Recursive declarations yield cycles. The search visits each type parameter at most once ([Section 5.6](report/technical-report.md#sec-search)).
- **Recursive types.** Inferred types are traversed with a queue and a visited set of pairs of type and position. The reviewed version used recursion and a set of types only ([Section 5.5](report/technical-report.md#sec-uses-inferred)).
- **Memoization.** Uses and decisions are cached for the lifetime of a TypeScript program, so files that share declarations share the results ([Section 5.7](report/technical-report.md#sec-caches)).
- **Analysis budget and termination.** The search expands at most 50 types per declaration. The submitted candidate, `cbd1deb0a`, counts them for each member of a class separately and adds a limit of 5,000 different types for the class. The search therefore ends on types that expand without end, and `void` is accepted when a limit is reached ([Section 5.8](report/technical-report.md#sec-termination)).
- **Compiler integration.** The analysis uses the public TypeScript compiler API and the parser services of typescript-eslint. Without type information, the rule leaves type arguments unchecked ([Sections 6.2](report/technical-report.md#sec-compiler-api) and [6.4](report/technical-report.md#sec-arch-rule)).

With $n$ type parameters, $m$ edges and $q$ type arguments to judge, all searches together take $O(q(n+m))$ steps ([Section 5.8.3](report/technical-report.md#sec-complexity)).

<a id="evaluation"></a>

## Experimental Evaluation

The builds are identified by their commits. Results of different builds are never combined.

| Build | Commit | Status |
| --- | --- | --- |
| baseline | `05c212380` | released upstream rule |
| v2.0.0 | `7e62194e0` | version that was reviewed |
| `bd0fe74d3` | `bd0fe74d3` | corrections after the review; published in the pull request, not reviewed |
| `fc90becff` | `fc90becff` | earlier commit of the pull request, not reviewed |
| `cbd1deb0a`: member limit | `cbd1deb0a`, measured as the local commit `a30589dd9` with the same source tree | **submitted candidate**, newest commit of the pull request, not reviewed |
| three local variants: shared, selective and selective member limit | local commits on top of `fc90becff` | research variants; not published and not part of the pull request |

### Curated test cases

97 cases in 11 categories, of which 93 are decided by the reference semantics and 4 are ambiguous ([Section 8.1](report/technical-report.md#sec-suite-results)).

| Build | TP | FP | TN | FN | Not run | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| baseline | 13 | 11 | 37 | 27 | 5 | 0.542 | 0.325 |
| v2.0.0 | 33 | 0 | 52 | 8 | 0 | 1.000 | 0.805 |
| `bd0fe74d3` | 34 | 0 | 52 | 7 | 0 | 1.000 | 0.829 |
| `fc90becff` | 34 | 0 | 52 | 7 | 0 | 1.000 | 0.829 |
| four limit variants | 34 | 0 | 52 | 7 | 0 | 1.000 | 0.829 |

### Real-world evaluation

1,377 `void` type arguments and defaults in 223 files, of which 3 are ambiguous ([Section 8.2](report/technical-report.md#sec-realworld)).

| Build | TP | FP | TN | FN | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| baseline | 0 | 0 | 1,316 | 58 | n/a | 0.000 |
| v2.0.0 and all later builds | 58 | 0 | 1,316 | 0 | 1.000 | 1.000 |

None of the 1,377 occurrences reaches the code that was corrected after the review. The equal results of the later builds are evidence against a regression and not evidence of an improvement.

![Outcomes per build on the curated suite and on real code](figures/generated/fig08-diagnostic-behavior.png)

### Regression testing

On `fc90becff`, the tests of the two rules pass on three parser backends: 458 with the classic TypeScript backend, and 454 each with tsgo and tsrs, where 4 are skipped ([Section 8.3](report/technical-report.md#sec-regression)). The 574 units taken from the rule's own tests give the same reports for v2.0.0 and all later builds.

### Adversarial cases

Wrong decisions on programs that were written to make the analysis fail ([Section 8.4](report/technical-report.md#sec-adversarial)). *No end* means that the analysis overflowed the stack or exhausted the heap.

| Programs | v2.0.0 | `bd0fe74d3` | `fc90becff` | Shared limit | Selective limit |
| --- | ---: | ---: | ---: | ---: | ---: |
| 15 cases made from the review | 7 | 0 | 0 | 0 | 0 |
| 12 probes of the corrections | 9 | 6 | 2 | 1 | 1 |
| 36 class fields | 25 false | 24 false | 0 | 0 | 0 |
| 17 finite inferred types | 0 | 10 missed | 10 missed | 3 missed | 1 missed |
| 10 endless inferred types | 10 no end | 0 | 0 | 0 | 0 |
| 8 classes with many fields | 0 | 0 | 2 missed | 0 | 0 |

Six of the seven failures of v2.0.0 on the review cases are wrong decisions. The seventh is a stack overflow of the lint rule on a program that the compiler accepts. Programs on which the compiler itself overflows are recorded separately ([Section 10.5](report/technical-report.md#sec-errors-compiler)).

### Performance evaluation

Median cold time of the rule on an Intel Core i9-9880H, measured on 2026-12-20 with builds up to v2.0.0 ([Section 8.5](report/technical-report.md#sec-experiments)).

| Program | baseline | v2.0.0 |
| --- | ---: | ---: |
| without `void` type arguments | 75.2 ms | 74.8 ms |
| 1,000 calls with `void` type arguments | 32.4 ms | 66.7 ms |
| 300 inferred return types, the largest overhead of the 17 synthetic scenarios | 41.9 ms | 160.1 ms |
| 248 source files of typescript-eslint | 381.6 ms | 380.8 ms |

Caching per program (v1.3.0) reduced the cold time of 80 files that share declarations from 439.5 to 86.1 ms. The performance of `bd0fe74d3` and `fc90becff` was not measured in these experiments. A separate run compares the later builds with each other ([Section 8.7.3](report/technical-report.md#sec-later-cost)).

### Resource consumption

On the scenario that allocates most, the cold lint allocates 57.0 MB at v1.2.0 and 22.8 MB from v1.3.0 on. The caches do not keep a TypeScript program alive after its last use in 8 of 9 measurements; the exception did not recur in the repetitions ([Section 8.6](report/technical-report.md#sec-exp-memory)).

### Cost on adversarial programs

These programs were written to strain the search and say nothing about ordinary code. On the largest hub graph, with 1,600 type parameters, the cold lint takes 745.1 ms at v2.0.0 and 127.4 ms at the baseline, and the time grows quadratically ([Section 8.5.5](report/technical-report.md#sec-exp-f)).

The later builds were compared on inferred types ([Section 8.7.3](report/technical-report.md#sec-later-cost)). On types that expand without end, the shared limit takes up to 9.9 times the time and 12.3 times the heap growth of `bd0fe74d3`; the selective limit takes 0.49 to 1.71 times the time and the member limit 0.43 to 1.22 times. These programs do not show the worst case of the selective limit. It counts separately for each inferred member of a class and for each declaration, and no limit covers the class as a whole, so a class with many members whose types come from many declarations multiplies the work.

Classes with many members show this ([Section 8.7.4](report/technical-report.md#sec-many-members)). One lint of a class with 100 fields whose types come from 100 declarations each costs, as the median of five runs on an idle machine (heap growth: three runs with a semi-space of 512 MB):

| | `bd0fe74d3` | `fc90becff` | Shared limit | Selective limit | Member limit |
| --- | ---: | ---: | ---: | ---: | ---: |
| Processor instructions, billions | 1.8 | 3.0 | 2.4 | 30.4 | 2.6 |
| Types created by the checker | 1 | 12,346 | 4,206 | 615,946 | 7,690 |
| Elapsed time, s | 0.01 | 0.13 | 0.10 | 2.3 | 0.09 |
| Heap growth, MB | 5 | 43 | 21 | 790 | 26 |
| The invalid `void` | reported | missed | missed | reported | missed |

The figures cannot be compared with the times above; the instructions include loading the rule. The time depends strongly on the load of the machine: earlier single runs of the selective limit under load had taken 6.7 s, and 10.0 s for 100 methods instead of fields (2.7 s on the idle machine). `bd0fe74d3` finds the invalid `void` because it does not look into fields; for the same reason it reports valid classes wrongly. The member limit avoids the cost of the selective limit by a second limit for the whole class, but it misses the invalid `void`, misses some classes with more than 5,000 types that `fc90becff` reports, and does not bound the time if many members have the same type. No variant is better than `fc90becff` in every respect. In the source code that was examined, no class comes near any of the limits. The member limit is published as `cbd1deb0a`; the other variants are not published.

Before it was submitted, the member limit was compared with `fc90becff` once more, on 712 programs. It corrects 145 missed reports and loses nine, all in classes that need more than 5,000 different types. Among the 677 programs that the reference semantics decides, neither build reports a valid use. On the 1,377 uses in real code nothing changes, because none of them reaches the code that differs.

<a id="requirements"></a>

## Requirements

| Purpose | Requirement |
| --- | --- |
| Checking the files and the reported numbers | Python 3.9 or later, standard library only |
| Repeating the experiments | Node.js 25.9.0, or another version with `--experimental-strip-types`; pnpm; Git; Bash; Python 3 (3.12.9 was used) |
| Compiler and linter | TypeScript 6.0.3, ESLint 10.16.0 and `@typescript-eslint/parser` 8.76.0, installed with the checkout below; some later runs used ESLint 10.17.0 and parser 8.77.0 |
| Building the PDF editions | TeX Live; for the Chinese editions also XeTeX and the Noto CJK fonts ([BUILD.md](BUILD.md)) |
| Operating system | macOS 14.2.1 was used for all recorded results; the scripts were not tried on Linux or Windows |
| Hardware | Intel Core i9-9880H, 16 GB of memory |
| Disk space | about 2 GB, of which 1.1 GB for the checkout and 0.1 GB for the builds |

[Appendix B](report/technical-report.md#app-dependencies) lists all versions.

<a id="setup"></a>

## Set Up

Clone this repository. This is sufficient for checking the recorded results:

```bash
git clone https://github.com/samsonliu11/typescript-void-static-analysis.git
cd typescript-void-static-analysis
```

The experiments also need a checkout of the author's [fork of typescript-eslint](https://github.com/samsonliu11/typescript-eslint), which contains the studied commits. The real-world corpora are the sources and the installed packages of this checkout, so it has to be at exactly this commit:

```bash
git clone https://github.com/samsonliu11/typescript-eslint.git ../typescript-eslint
cd ../typescript-eslint
git checkout --detach 7e62194e0f5b3c62c510092b26286acbb96424b5
pnpm install && pnpm run build
cd ../typescript-void-static-analysis
```

Configure the environment. The commands are written for Bash; zsh does not split `$RUN` into words. The scripts read the checkout and never write to it; the builds of the rule are written to `VOID_WORK`:

```bash
export TSESLINT_REPO=$(cd ../typescript-eslint && pwd)
export VOID_WORK=$(mktemp -d)
export S=experiments/scripts
export RUN="node --no-warnings --experimental-strip-types"
```

Prepare the implementations, extracted from the checkout at their commits:

```bash
$S/build-variants.sh
```

Verify the installation. The command prints the uses of each type parameter in a file of examples; the first three lines belong to the example of Figures 4 and 6:

```bash
$RUN $S/explain-uses.mts v2.0.0 experiments/datasets/explain-figure-examples.ts
```

```text
R of Result                  meaningful=false this=false passedTo=[T of Handler, V of Chain]
T of Handler                 meaningful=false this=false passedTo=[U of Box]
U of Box                     meaningful=true this=false passedTo=[]
```

<a id="usage"></a>

## Usage

**Input.** `explain-uses.mts` takes a build and a TypeScript file and prints how each type parameter of the file is used. The optional third argument restricts the output to the given declarations:

```bash
$RUN $S/explain-uses.mts fc90becff path/to/file.ts Container,Callback
```

**Execution.** The evaluation scripts take the builds as a comma-separated list and write one JSON file or directory:

```bash
$RUN $S/correctness.mts results/raw/correctness baseline,v2.0.0
$RUN $S/realworld.mts libs baseline,v2.0.0 results/raw/realworld/libs.json
```

**Output.** Raw results are written to `results/raw`. Summaries in Markdown and JSON are generated from them into `results/summaries`, and tables in CSV into `results/processed`. Each raw file records the versions of Node.js, TypeScript, ESLint and the parser.

**Configuration.**

| Name | Kind | Meaning |
| --- | --- | --- |
| `TSESLINT_REPO` | environment variable | checkout of typescript-eslint, only read |
| `VOID_WORK` | environment variable | directory for the builds of the rule |
| `VOID_BUDGET` | environment variable | budget of the build `bd0fe74d3-budget`; 50 by default |
| `<variants>` | argument | builds made by `build-variants.sh`, for example `baseline,v2.0.0,fc90becff` |
| `<corpus>` | argument of `realworld.mts` | `sources`, `libs`, `packages` or `tests` |
| `<suite>` | argument of `run-benchmarks.sh` | `synthetic`, `syntax`, `depth`, `graph`, `shared`, `files`, `options`, `realistic`, `coldstart` or `memory`; all by default |

[Appendix B.4](report/technical-report.md#tab-options) describes the options of the lint rule itself.

<a id="reproduction"></a>

## Reproducing the Experiments

### Quick verification

These commands check every file against its checksum and recompute the reported numbers from the raw results. They need Python 3.9 or later and take less than a minute:

```bash
shasum -a 256 -c SHA256SUMS --quiet
python3 scripts/check-repository.py
```

### Complete reproduction

The experiments below use the environment of [Set Up](#setup). They overwrite the recorded files in `results/`, so they should be run in a copy of the repository. EXP-1 to EXP-10 are deterministic: they give the same decisions in every run.

| Experiment | RQ | Dataset | Builds | Expected result | Report | Runtime |
| --- | --- | --- | --- | --- | --- | ---: |
| EXP-1 Curated suite | RQ2, RQ8 | 97 cases | `$ALL`, `$NEXT` | Tables 13 and 14 | [8.1](report/technical-report.md#sec-suite-results) | 4 min 41 s |
| EXP-2 Real code | RQ8 | `libs`, `packages`, `sources` | `$NEXT` | 58 of 58 reported, no false report (Table 15) | [8.2](report/technical-report.md#sec-realworld) | 18 min 15 s |
| EXP-3 The rule's own tests | RQ8 | `tests`, 574 units | `$NEXT` | no difference between v2.0.0 and later builds | [8.3.1](report/technical-report.md#sec-tests-corpus) | 18 min 42 s |
| EXP-4 Review cases | RQ8, RQ10 | 15 cases | `tsc`, `$NEXT` | v2.0.0: 7 wrong; later builds: 0 (Table 22) | [8.4.1](report/technical-report.md#sec-review) | 25 min 9 s |
| EXP-5 Probes | RQ10 | 12 probes | `$NEXT` | 9, 6 and 2 wrong (Table 22) | [8.4.2](report/technical-report.md#sec-probes) | 49 s |
| EXP-6 Fields and inferred types | RQ10 | 71 programs | `$NEXT` | Table 22 | [8.4.3](report/technical-report.md#sec-later-results) | 6 min 58 s |
| EXP-7 Tuple rest shapes (D1) | RQ10 | 18 shapes | `$NEXT` | the same as v2.0.0 | [10.2.1](report/technical-report.md#sec-d1) | 30 s |
| EXP-8 Omitted arguments (D3) | RQ10 | [`void-omission`](experiments/datasets/void-omission) | three compilers | the omission fails at generic calls | [10.2.3](report/technical-report.md#sec-d3) | 14 s |
| EXP-9 Designs of the bound | RQ8, RQ10 | 14 programs | four commits | Table 24 | [8.7.2](report/technical-report.md#sec-budget-results) | 10 s |
| EXP-10 Prototype corrections | RQ10 | patches for D1 to D3 | v2.0.0 with patches | recall 0.951 with all three; 11 existing tests fail by design | [10.2.4](report/technical-report.md#sec-combined) | 10 min 32 s |
| EXP-11 Parser backends (experiment J) | RQ8 | tests of two rules | `fc90becff` | 458, 454 and 454 passed | [8.3.2](report/technical-report.md#sec-exp-backends) | 1 min 41 s |
| EXP-12 Performance and memory (experiments A to I, K) | RQ9 | synthetic scenarios, 248 source files | up to v2.0.0 | Tables 38 to 42; times depend on the machine | [8.5](report/technical-report.md#sec-experiments), [8.6](report/technical-report.md#sec-exp-memory) | 2 h 51 min |
| EXP-13 Cost of the later builds | RQ9 | 14 programs | `bd0fe74d3` and later | Table 25; times depend on the machine | [8.7.3](report/technical-report.md#sec-later-cost) | 1 min 21 s on an idle machine |
| EXP-14 Classes with many members | RQ9, RQ10 | 129 programs, 1,200 random classes | `bd0fe74d3` and later | Tables 26 to 28; decisions and types are deterministic, times depend on the machine | [8.7.4](report/technical-report.md#sec-many-members) | 5 min 15 s on an idle machine |

The runtimes come from validation runs on a machine with other load; an idle machine needs less time. For `$NEXT` they include the shared and the selective limit, and for EXP-13 all four limit variants; EXP-14 was timed with the published builds only. The member limit can be built as `cbd1deb0a`. The three other local builds cannot be repeated, because their source is not published ([Section 11.4](report/technical-report.md#sec-threats-reproducibility)). [REPRODUCIBILITY.md](REPRODUCIBILITY.md) states the load and contains the commands for the experiments of the earlier report versions.

```bash
export ALL=baseline,v1.0.0,v1.1.0,v1.2.0,v1.3.0,v2.0.0,v2.0.0-restfix,v2.0.0-ctorfix,v2.0.0-usesitefix,v2.0.0-allfixes
export NEXT=v2.0.0,bd0fe74d3,fc90becff
export P=results/raw/subsequent-revisions

# EXP-1
$RUN $S/correctness.mts results/raw/correctness $ALL
$RUN $S/correctness.mts $P/correctness $NEXT
# EXP-2 and EXP-3
for c in libs packages sources tests; do $RUN $S/realworld.mts $c $NEXT $P/realworld/$c.json; done
# EXP-4
$RUN $S/review-symptoms.mts tsc,$NEXT $P/review/review-symptoms.json
# EXP-5
$RUN $S/post-review-probes.mts $NEXT $P/review/probes.json
# EXP-6
$RUN $S/subsequent-revisions.mts cases $NEXT $P/cases.json
# EXP-7
$RUN $S/tuple-rest.mts $P/correctness/tuple-rest.json $NEXT
# EXP-8, prints its result
$S/void-omission.sh
# EXP-9
$RUN $S/bound-designs.mts results/raw/post-review/budget/designs.json
# EXP-10, prints its result
experiments/regression/verify-correction.sh experiments/regression/all-corrections
# EXP-11, writes to results/raw/backends
$S/backends.sh 1 fc90becff6d0d74a35eb6a1ce9f823561f8bf7d8
# EXP-12, writes to results/raw/benchmarks
$S/run-benchmarks.sh
# EXP-13
$RUN --expose-gc --max-semi-space-size=512 $S/subsequent-revisions.mts cost ${NEXT#*,} $P/cost-idle.json
# EXP-14
M=results/raw/many-members
$RUN $S/many-members.mts decide ${NEXT#*,} $M/decisions.json
for i in 1 2 3 4 5 6; do $RUN $S/many-members.mts random ${NEXT#*,} $M/random-$i.json $i 200; done
$RUN $S/real-class-types.mts $M/real-class-types.json
$RUN $S/many-members.mts cost ${NEXT#*,} $M/cost.json 3 O1,O2,O3,O4,B1000.1,B1000.11,A7,A14,A15,A16,A17,A18,A19,A20,S1,S2,S3,S4
$RUN $S/many-members.mts memory ${NEXT#*,} $M/memory.json 3 A19,A20
```

The last commands generate the summaries and compare the rerun with the recorded results, where `<recorded>` is an unchanged copy of this repository. The comparison ignores durations and stack traces:

```bash
python3 $S/summarize-correctness.py results/raw/correctness/cases.json results/processed/correctness-matrix.csv results/summaries/correctness.md
python3 $S/summarize-subsequent-revisions.py
python3 $S/summarize-many-members.py
python3 scripts/compare-results.py <recorded>/results/raw results/raw
```

<a id="datasets"></a>

## Datasets

| Dataset | Size | Location |
| --- | --- | --- |
| Curated suite | 97 cases, 93 decided, 4 ambiguous | [`correctness-cases.mts`](experiments/regression/correctness-cases.mts) |
| Real-world corpus | 1,377 occurrences in 223 files, 1,374 decided, 3 ambiguous | [`realworld-occurrences.csv`](results/processed/realworld-occurrences.csv) |
| Reference classification | 27 receiving declarations with rule and rationale | [`realworld-classification.json`](experiments/datasets/realworld-classification.json) |
| Compiler witnesses | programs that support the classification | [`realworld-witnesses.json`](experiments/datasets/realworld-witnesses.json) |
| Review cases and probes | 15 and 12 programs | [`review-symptoms.mts`](experiments/scripts/review-symptoms.mts), [`post-review-probes.mts`](experiments/scripts/post-review-probes.mts) |
| Fields and inferred types | 36 fields, 17 finite and 10 endless types, 8 classes with many fields | [`subsequent-revisions.mts`](experiments/scripts/subsequent-revisions.mts), [`field-shapes.json`](experiments/regression/field-shapes.json) |
| Classes with many members | 78 programs around the limits, 13 around a total of 5,000 types, 32 adversarial and 4 ordinary ones, 2 in two orders, 1,200 random classes | [`many-members.mts`](experiments/scripts/many-members.mts) |

**Provenance and collection.** The curated cases come from issue #8113 and its discussion, from earlier issues, from the documentation and tests of the rule, and from the corner cases of the analysis. The real-world corpus consists of the sources of typescript-eslint (4 occurrences), the library declarations of TypeScript and `@types/node` (346), and the declaration files of 11 installed packages (1,027).

**Inclusion and exclusion.** Every `void` type argument and every `void` default of a type parameter in these files is included. The snippets of the rule's own tests are linted as a further corpus but are not part of the 1,377 occurrences, because they have no classification of their own.

**Annotation.** The 1,377 occurrences are received by 27 declarations. The author classified each declaration by hand and recorded the applicable rule and a rationale. A program checked by the compiler supports the classifications that depend on the parameter rule or on the absence of a meaningful use.

**Reference semantics.** Eight rules, R1 to R8, derived from issue #8113 define the expected decision ([Section 4.3](report/technical-report.md#sec-reference)). An observation is *ambiguous* if they do not decide it; it is then reported separately and not counted.

**Format.** The cases are TypeScript objects with an identifier, the program, the expected number of reports and the rule. The occurrences are rows with the file, the position, the receiving declaration, the expected decision and the result of each build. [Appendix C](report/technical-report.md#app-datasets) describes the construction.

**Limitations.** One person selected the cases and classified the declarations. The corpus contains declaration files and the sources of one project, and no application code. `Promise` accounts for 70 % of its occurrences.

**Availability and licensing.** The datasets are part of this repository under the MIT license. Third-party packages are not redistributed; the scripts read them from the installed checkout. [LICENSES.md](LICENSES.md) lists the included third-party material.

<a id="repository-structure"></a>

## Repository Structure

| Path | Content |
| --- | --- |
| [`report`](report) | the report in three languages as PDF and Markdown, the LaTeX sources and `build.sh` |
| [`figures`](figures) | the figures in three languages and the scripts that draw them from the results |
| [`experiments/scripts`](experiments/scripts) | scripts that build the variants, run the experiments and summarize the results |
| [`experiments/regression`](experiments/regression) | curated suite, class fields, patches of the prototype corrections |
| [`experiments/datasets`](experiments/datasets) | reference classification, compiler witnesses, test files of the rule |
| [`experiments/benchmarks`](experiments/benchmarks) | generators of the synthetic scenarios |
| [`results`](results) | raw results, processed tables, summaries |
| [`evidence`](evidence) | saved GitHub responses, CI logs, implementation history, validation records |
| [`references`](references) | metadata of the cited articles, access log of the cited pages |
| [`scripts`](scripts) | generators of the report's tables, excerpts and Markdown editions; repository checks |

`SHA256SUMS` contains the checksum of every other file.

<a id="limitations"></a>

## Limitations and Threats to Validity

- **Internal validity.** Other programs ran on the machine during the measurements, and its processor was throttled. Times are therefore compared only between builds of the same run. The cost of the later builds was measured again on the idle machine: the first run of EXP-13 had been 1.7 to 10.6 times as slow. The corrections, the cases and the evaluation come from the same author ([Section 11.1](report/technical-report.md#sec-threats-internal)).
- **External validity.** The real-world corpus comes from one project and its dependencies and contains no application code. None of its occurrences exercises the corrected code. The results do not estimate precision or recall for other projects ([Section 11.2](report/technical-report.md#sec-threats-external)).
- **Construct validity.** The reference semantics is the author's reading of issue #8113. A different decision by the maintainers would change the counts. One annotator classified the declarations, without a second rater ([Section 11.3](report/technical-report.md#sec-threats-construct)).
- **Reproducibility.** The decisions are deterministic for fixed commits and dependency versions. Times are not, and the point at which a stack overflow occurs depends on Node.js and its stack size. The source of the three local variants and of the rejected designs is not published, so their recorded results cannot be reproduced. The decisions recorded for the member limit were repeated with the public commit `cbd1deb0a` ([Section 11.4](report/technical-report.md#sec-threats-reproducibility)).
- **Implementation.** The analysis judges declarations without instantiating them. It misses invalid uses that depend on an instantiation, on more than 50 types of one declaration in one member, on more than 5,000 types in one class, or on the defects D1 and D3 ([Sections 10.6](report/technical-report.md#sec-pr-remaining) and [12.2](report/technical-report.md#sec-limits-declaration)).

<a id="upstream-contribution"></a>

## Upstream Contribution

Status observed on 2026-12-25 at 08:54:56 UTC ([saved responses](evidence/github/raw/head-cbd1deb0a-2026-12-25)): issue [#8113](https://github.com/typescript-eslint/typescript-eslint/issues/8113) is open. Pull request [#13433](https://github.com/typescript-eslint/typescript-eslint/pull/13433) is open, requires a review and is not merged. A member of the project labeled it *DO NOT MERGE* and *breaking change*. All 34 checks passed on its newest commit, `cbd1deb0a`.

| Stage | Reference | Status |
| --- | --- | --- |
| Original proposal | issue #8113 | open; written by the maintainers and contributors of typescript-eslint |
| Submitted and reviewed implementation | `7e62194e0` (v2.0.0) | reviewed on 2026-12-20 by [@hoanle0126](https://github.com/hoanle0126), a contributor, with four comments |
| Subsequent revisions in the pull request | `bd0fe74d3` to `cbd1deb0a`, the submitted candidate | published; no reviewer has responded |
| Local experiments | shared limit (`6a02639a7`), selective limit (`46521b69b`), selective member limit (`3b4194e56`), ten rejected designs | not published and not proposed; kept as alternatives for research, only their results are recorded here |
| Original commit of the submitted candidate | member limit (`a30589dd9`) | not published; same source tree as `cbd1deb0a` ([record](evidence/implementation/submitted-candidate.json)) |
| Prototype corrections | patches for D1 to D3 | experiments, not proposed; [patches](experiments/regression) |
| Accepted or merged changes | none | none |

The review reported five defects, RV1 to RV5. The author corrected them and marked the four review threads as resolved; the reviewer has not confirmed the corrections.

| Finding | Defect in v2.0.0 | State at `cbd1deb0a` |
| --- | --- | --- |
| RV1 | a fix of `no-unnecessary-type-arguments` removes required type arguments of `typeof import()` | corrected |
| RV2 (also D2) | type arguments of `new` are unchecked if the class declares a constructor | corrected; a class expression held by a variable is still unchecked |
| RV3 | false reports on class fields that hold functions | corrected |
| RV4 | the decision depends on the order of members | corrected |
| RV5 | stack overflow on recursive inferred types | corrected by a budget, which introduces missed reports |
| D1 | a required tuple rest parameter is treated as optional | **unresolved** |
| D3 | the parameter rule also applies to generic calls, where TypeScript does not allow the omission | **unresolved** |

Known missed reports beyond the limits also remain: more than 50 types of one declaration in one member, and more than 5,000 types in one class, which `cbd1deb0a` introduced. The limits do not bound the time if many members share one large type, and an improvement in real code is not demonstrated ([Sections 10.6](report/technical-report.md#sec-pr-remaining) and [12.2](report/technical-report.md#sec-limits-declaration)).

The baseline rule, the proposal and many of the ideas are the work of the typescript-eslint maintainers and contributors ([Section 1.4](report/technical-report.md#sec-attribution)). The author's contribution is the implementation in the pull request, the reference semantics, the experiments and the analysis. The implementation, the experiments and the report were developed with AI-assisted tools under the author's direction and review.

<a id="downloads"></a>

## Downloads

| Artifact | English | 简体中文 | 繁體中文 |
| --- | --- | --- | --- |
| Technical report 1.2.0, PDF | [PDF](report/technical-report.pdf) | [PDF](report/technical-report.zh-CN.pdf) | [PDF](report/technical-report.zh-TW.pdf) |
| Technical report 1.2.0, online | [Markdown](report/technical-report.md) | [Markdown](report/technical-report.zh-CN.md) | [Markdown](report/technical-report.zh-TW.md) |
| README | [README.md](README.md) | [README.zh-CN.md](README.zh-CN.md) | [README.zh-TW.md](README.zh-TW.md) |

| Published release | Files |
| --- | --- |
| [v1.2.0](https://github.com/samsonliu11/typescript-void-static-analysis/releases/tag/v1.2.0), three languages | report (PDF): [English, 120 pages](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.2.0/technical-report.pdf), [Simplified Chinese, 120 pages](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.2.0/technical-report.zh-CN.pdf), [Traditional Chinese, 122 pages](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.2.0/technical-report.zh-TW.pdf); [archive with data and scripts (ZIP)](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.2.0/typescript-void-static-analysis-v1.2.0.zip), [checksum of the archive](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.2.0/typescript-void-static-analysis-v1.2.0.zip.sha256), [checksums of its files](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.2.0/SHA256SUMS) |
| [v1.1.0](https://github.com/samsonliu11/typescript-void-static-analysis/releases/tag/v1.1.0), English only | [report (PDF, 91 pages)](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.1.0/technical-report.pdf), [archive with data and scripts (ZIP)](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.1.0/typescript-void-static-analysis-v1.1.0.zip), [checksums](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.1.0/SHA256SUMS) |

The versions of the report are not those of the implementation: v1.0.0 to v2.0.0 in the text of the report are versions of the lint rule.

<a id="citation"></a>

## Citation

```bibtex
@techreport{liu2026void,
  author = {Liu, Samson},
  title  = {Type-Aware Static Analysis of Void Type Usage in {TypeScript}: Design, Implementation, and Empirical Evaluation},
  number = {TR-VOID-13433},
  year   = {2026},
  month  = dec,
  note   = {Version 1.2.0},
  url    = {https://github.com/samsonliu11/typescript-void-static-analysis}
}
```

[CITATION.cff](CITATION.cff) contains the same data. "Technical report" describes the format: no institution issued or reviewed it.

<a id="license"></a>

## License

[MIT](LICENSE), except for the third-party material listed in [LICENSES.md](LICENSES.md). The layout of the report uses the [technical report template](https://github.com/norlab-ulaval/template-technicalReport) of the Northern Robotics Laboratory (MIT license). This does not imply an affiliation or endorsement.
