# Type-Aware Static Analysis of Void Type Usage in TypeScript

**Design, Implementation, and Empirical Evaluation**. Technical report
TR-VOID-13433 by Samson Liu ([@samsonliu11](https://github.com/samsonliu11)),
version 1.1.0, December 23, 2026.

**[Read the report (PDF)](report/technical-report.pdf)** ·
[Markdown edition](report/technical-report.md) · [Abstract](ABSTRACT.md) ·
[Reproduce the results](REPRODUCIBILITY.md)

> [!IMPORTANT]
> The implementation studied here is
> [typescript-eslint pull request #13433](https://github.com/typescript-eslint/typescript-eslint/pull/13433).
> When its status was last recorded (2026-12-23T07:33:04Z) it was **open, under
> review and not merged**, with four unresolved review comments and the labels
> *DO NOT MERGE* and *breaking change*. This is an independent report, not a
> publication of the typescript-eslint project, and no maintainer has accepted
> the design.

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

## Approach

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

## Results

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

**Two kinds of versions.** v1.0.0 to v2.0.0 in the text are versions of the
*implementation*, tagged in the author's fork of typescript-eslint. This *report*
has its own releases: 1.0.0 evaluates `7e62194e0`, and 1.1.0 adds `bd0fe74d3`.
[CHANGELOG.md](CHANGELOG.md) lists the changes.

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

[BUILD.md](BUILD.md) explains how to build the PDF. `SHA256SUMS` has the
checksum of every other file: `shasum -a 256 -c SHA256SUMS`.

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

## License and citation

[MIT](LICENSE), except for third-party material listed in
[LICENSES.md](LICENSES.md). To cite the report, use
[CITATION.cff](CITATION.cff).
