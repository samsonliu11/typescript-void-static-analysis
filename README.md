# Type-Aware Static Analysis of Void Type Usage in TypeScript

**Design, Implementation, and Empirical Evaluation**. Technical report
TR-VOID-13433 by Samson Liu ([@samsonliu11](https://github.com/samsonliu11)),
version 1.1.0, December 23, 2026.

**[Download the report (PDF, 91 pages)](https://github.com/samsonliu11/typescript-void-static-analysis/releases/download/v1.1.0/technical-report.pdf)** ·
[Read it here](report/technical-report.pdf) ·
[Markdown edition](report/technical-report.md) ·
[Release v1.1.0](https://github.com/samsonliu11/typescript-void-static-analysis/releases/tag/v1.1.0)

> [!IMPORTANT]
> The implementation studied here is
> [typescript-eslint pull request #13433](https://github.com/typescript-eslint/typescript-eslint/pull/13433).
> When its status was last recorded (2026-12-23T07:33:04Z) it was **open, under
> review and not merged**, with four unresolved review comments and the labels
> *DO NOT MERGE* and *breaking change*. This is an independent report, not a
> publication of the typescript-eslint project, and no maintainer has accepted
> the design.

## Abstract

TypeScript's `void` is meaningful as a return type and in few other places. The
typescript-eslint rule `no-invalid-void-type` reports other uses, but it judges
type arguments by syntax alone: it accepts `Container<void>` for a container of
data and reports `f<void>()` for a function that returns its type parameter.
Issue [#8113](https://github.com/typescript-eslint/typescript-eslint/issues/8113)
proposes to use type information instead. This report describes and evaluates
an implementation of that proposal, submitted as pull request
[#13433](https://github.com/typescript-eslint/typescript-eslint/pull/13433),
which at the time of writing is **open, under review and not merged**.

The implementation asks how the *type parameter* that receives `void` is used.
It summarizes each type parameter's declarations, follows type parameters that
are passed on to others through a possibly cyclic graph, and caches both
results for the lifetime of a TypeScript program. The report fixes a reference
semantics derived from the issue and judges ten builds of the rule against it.
On a curated suite of 97 cases, 93 of them decided, precision rises from 0.542
to 1.000 and recall from 0.325 to 0.805. On 1,377 `void` type arguments and
defaults in library declarations, installed packages and the project's
sources, the implementation finds all 58 that the semantics requires to be
reported, where the baseline finds none, and makes no false report. The rule
costs nothing measurable on a program without `void` type arguments and up to
120 ms on synthetic scenarios with hundreds or thousands of them; caching per
program cuts the cold time of a multi-file scenario from 440 to 86 ms.

The evaluation also found three defects in the implementation, and an
independent review of the pull request reported five, one of which is the same.
All are documented with minimal reproductions.

After the review, the author corrected the five reported defects. The walk of
inferred types now uses a queue, distinguishes the positions a type is used in,
and expands at most 50 types per declaration. On 15 cases made from the review,
the reviewed version fails seven, six with a wrong decision and one with a stack
overflow, and the corrected version none. Recall on the suite rises from 0.805
to 0.829 with precision still at 1.000. The results on real code are identical,
but none of the 1,377 uses reaches the corrected code, so they show no regression
rather than a success. Two of the study's three defects, some false reports on
class fields, and missed reports beyond the 50-type budget remain. The data,
scripts and raw results are in this repository.

## The question

The lint rule
[`no-invalid-void-type`](https://typescript-eslint.io/rules/no-invalid-void-type/)
reports `void` where it has no meaning. For type arguments, the released rule
looks only at syntax:

```ts
type Container<T> = { value: T };
type A = Container<void>; // a container of nothing: accepted

declare function mx<T>(): T;
mx<void>(); // void is a return type here: reported
```

Both decisions are wrong, and syntax cannot do better: the answer depends on
how the declaration that receives `void` uses its type parameter. Issue
[#8113](https://github.com/typescript-eslint/typescript-eslint/issues/8113)
proposes to look at that declaration with type information. The pull request
implements the proposal, and the report describes how it works, what it costs
and where it is wrong.

## Findings

The builds are judged against a reference semantics that the report derives
from the issue (Section 5.2). v2.0.0 (`7e62194e0`) is the pull request as it was
reviewed. `bd0fe74d3` has the author's corrections of the five defects that the
reviewer reported (Section 14).

| | Upstream baseline | v2.0.0 | bd0fe74d3 |
| --- | ---: | ---: | ---: |
| Correctness suite (97 cases, 93 decided): precision | 0.542 | 1.000 | 1.000 |
| Correctness suite: recall | 0.325 | 0.805 | 0.829 |
| Real code (1,377 occurrences): the 58 that must be reported | 0 found | 58 found | 58 found |
| Real code: false reports | 0 | 0 | 0 |
| Cases made from the review (15): not as expected | 4 | 7 | 0 |
| Cold lint, program without `void` type arguments | 75.2 ms | 74.8 ms | not measured |
| Cold lint, 1,000 calls with `void` type arguments | 32.4 ms | 66.7 ms | not measured |
| Cold lint, 248 source files of typescript-eslint | 381.6 ms | 380.8 ms | not measured |

![Outcomes per build on the correctness suite and on real code](figures/generated/fig08-diagnostic-behavior.png)

The suite is curated, not sampled, and one person set the ground truth, so the
rates describe agreement on these cases only (Sections 5.6 and 12.4). The equal
results on real code do not confirm the corrections: none of the 1,377
occurrences reaches the corrected code (Section 14.7).

**Defects.** The study found three defects in v2.0.0, D1 to D3 (Sections 11.3 to
11.5). The reviewer of the pull request,
[@hoanle0126](https://github.com/hoanle0126), independently reported five, RV1
to RV5; RV2 is the same as D2 (Section 11.7). At `bd0fe74d3` the reported cases of
RV1 to RV5 are corrected. **Not all known defects are:** D1 and D3 remain, some
class fields that hold functions are still reported wrongly, and an invalid `void`
can go unreported if its declaration expands into more than 50 types (Sections
14.8 and 14.9). Prototype corrections for D1 to D3 are in
[experiments/regression](experiments/regression).

### Versions of the report and of the implementation

The two are numbered separately. Release v1.1.0 of this repository is not v1.1.0 of
the implementation.

| Commit of typescript-eslint | Implementation | Evaluated since report release |
| --- | --- | --- |
| `7e62194e0` | v2.0.0, the version that was reviewed (tag in the author's fork) | v1.0.0 |
| `bd0fe74d3` | called milestone v2.1.0 in the author's notes; there is no such tag, so the report cites the commit | v1.1.0 |

v1.0.0 to v2.0.0 in the text of the report are versions of the implementation.
[CHANGELOG.md](CHANGELOG.md) lists the changes of the report.

## Architecture

![Modules of the implementation at v2.0.0](figures/generated/fig02-proposed-architecture.png)

- **Uses of a type parameter.** For the type parameter that receives `void`,
  the analysis collects how its declaration uses it: in a return type, as an
  array element, as the last required parameter, as a `this` parameter, or
  passed on to another type parameter. Inferred return types, conditional types
  and JSDoc declarations are included (Sections 6.3, 7.3 and 7.4).
- **A search over the graph of type parameters.** Type parameters that are
  passed on form a directed graph that can have cycles. `void` is accepted if a
  meaningful use can be reached (Section 7).
- **Caches that live as long as the program.** All files linted with one
  TypeScript program share the results; they are released with the program
  (Section 9).
- **A fallback without type information.** Type arguments are then accepted, and
  the older options keep their behavior (Section 6.1).
- **A bounded walk of inferred types**, added after the review: a queue instead of
  recursion, a visited set of types *and positions*, and at most 50 types expanded
  per declaration (Sections 14.3 and 14.4).

## Reproduce the results

Check the files and recount the reported numbers from the raw results. This needs
Python 3 only and takes under a minute:

```bash
git clone https://github.com/samsonliu11/typescript-void-static-analysis.git
cd typescript-void-static-analysis
shasum -a 256 -c SHA256SUMS --quiet
python3 scripts/check-repository.py
```

To run the experiments again, [REPRODUCIBILITY.md](REPRODUCIBILITY.md) has the
setup, the command and the duration of every step. They need Node.js, pnpm and a
checkout of the author's
[fork of typescript-eslint](https://github.com/samsonliu11/typescript-eslint),
which they only read. The outcomes are the same on every run; times are not.
[BUILD.md](BUILD.md) explains how to build the PDF.

## Contents

| Path | Content |
| --- | --- |
| [report](report) | the report as PDF and Markdown, and its LaTeX sources |
| [figures](figures) | the fourteen figures and the scripts that draw them from the results |
| [experiments](experiments) | correctness cases, corpora and ground truth, benchmarks, scripts, prototype patches |
| [results](results) | raw results, processed tables, summaries |
| [evidence](evidence) | saved GitHub responses, CI logs, milestone history, validation logs |
| [references](references) | metadata of the cited articles, access log of the cited pages |
| [scripts](scripts) | generators of the report's tables, excerpts and Markdown edition; repository checks |

`SHA256SUMS` has the checksum of every other file.

## Attribution

The baseline rule, the proposal and many of the ideas are the work of the
typescript-eslint maintainers and contributors; Section 2.2 of the report says
which part comes from whom. The author's contribution is the implementation in
the pull request, the reference semantics, the experiments and the analysis.
The implementation, the experiments and the report were developed with
AI-assisted tools under the author's direction and review.

The layout uses the
[technical report template](https://github.com/norlab-ulaval/template-technicalReport)
of the Northern Robotics Laboratory (MIT license). This does not imply an
affiliation or endorsement.

## Citation

```bibtex
@techreport{liu2026void,
  author = {Liu, Samson},
  title  = {Type-Aware Static Analysis of Void Type Usage in {TypeScript}: Design, Implementation, and Empirical Evaluation},
  number = {TR-VOID-13433},
  year   = {2026},
  month  = dec,
  note   = {Version 1.1.0},
  url    = {https://github.com/samsonliu11/typescript-void-static-analysis}
}
```

[CITATION.cff](CITATION.cff) has the same data. "Technical report" describes the
format: no institution issued or reviewed it.

## License

[MIT](LICENSE), except for third-party material listed in
[LICENSES.md](LICENSES.md).
