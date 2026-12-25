# Abstract

TypeScript's `void` is meaningful as a return type and in few other places. The
typescript-eslint rule `no-invalid-void-type` reports other uses, but it judges
type arguments by syntax alone: it accepts `Container<void>` for a container of
data and reports `f<void>()` for a function that returns its type parameter.
Issue
[#8113](https://github.com/typescript-eslint/typescript-eslint/issues/8113)
proposes to use type information instead. This report describes and evaluates an
implementation of that proposal, submitted as pull request
[#13433](https://github.com/typescript-eslint/typescript-eslint/pull/13433),
which was *open, under review and not merged* when it was last observed on
2026-12-25.

The implementation determines how the *type parameter* that receives `void` is
used. It summarizes the declarations of each type parameter, follows type
parameters that are passed on to others through a possibly cyclic graph, and
caches both results for the lifetime of a TypeScript program. The evaluation
uses a reference semantics derived from the issue. On a curated suite of 97
cases, 93 of them decided, precision increases from 0.542 for the baseline to
1.000 for the reviewed version, and recall from 0.325 to 0.805. On 1,377 `void`
type arguments and defaults in library declarations, installed packages and the
project's sources, the implementation finds all 58 that the semantics requires
to be reported, of which the baseline finds none, and makes no false report. The
rule has no measurable cost on a program without `void` type arguments and costs
up to 120 ms on synthetic scenarios with hundreds or thousands of them. On the
largest graph written to make its searches repeat work, it costs 615 ms. Caching
per program reduces the cold time of a multi-file scenario from 440 to 86 ms.

The study found three defects in the implementation, and the review of the
pull request reported five, one of which is the same. The reviewed version
decides seven of 15 cases derived from the review wrongly, one of them by a
stack overflow. The version after the corrections, `bd0fe74d3`, decides all 15
correctly, and recall on the suite increases to 0.829 at a precision of 1.000.
Its search of inferred types uses a queue and expands at most 50 types per
declaration, so it always ends and misses invalid uses beyond this budget. The
next published version, `fc90becff`, also infers the types of initialized
class fields. It decides all 36 fields of a test set correctly, of which its
predecessor reports 24 wrongly, and introduces a missed report in classes with
more than 50 such fields. Four variants with other limits miss fewer
invalid uses, and each has a price: on an adversarial class with 100 fields and
types from 100 declarations, one takes 2.3 s where `fc90becff` takes 0.13 s. The
variant that was submitted to the pull request, `cbd1deb0a`, avoids this cost and
corrects the missed reports in classes with many fields, but misses reports in
classes with more than 5,000 types that `fc90becff` makes. The results on real code are identical for all these
versions, but none of the 1,377 uses reaches the corrected code, so they are
evidence against a regression and not evidence of an improvement. Two of the
study's three defects remain.

**Keywords.** static analysis; type systems; TypeScript; `void` type; generic
types; type-aware linting; type inference; empirical evaluation.
