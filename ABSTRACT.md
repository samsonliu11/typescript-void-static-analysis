# Abstract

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

**Keywords.** static analysis, lint rules, TypeScript, generic types, type-aware
linting, empirical evaluation, software quality
