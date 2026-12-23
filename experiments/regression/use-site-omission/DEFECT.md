# D3. The parameter exception assumes an omission TypeScript does not perform at generic calls

Status: confirmed on `void-analysis-v1.2.0` through `void-analysis-v2.0.0`
(PR #13433 head `7e62194e0f5b3c62c510092b26286acbb96424b5`) with TypeScript
6.0.3, 7.1.0-dev.20261009.1 (tsgo) and tsrs 7.1.0-rc.1. The TypeScript
behaviour it depends on is a known design limitation, tracked in
microsoft/TypeScript#29131 (open). Not reported to typescript-eslint; the PR
is open and this finding has not been posted to it. Report section: 11.5.

## Background and attribution

TypeScript lets a caller leave out a trailing argument whose parameter type
is `void` (microsoft/TypeScript#27522, by Jack Williams, first released in
TypeScript 3.2). In typescript-eslint#8113, long-lazuli proposed (2026-07-13)
that the rule also accept a type argument "that lands in a parameter position
where TS itself treats `void` as omittable", with TanStack Query's
`mutation.mutate()` as the example. The PR implements this as rule R3: `void`
is meaningful for a type parameter used as the type of a signature's last
required parameter.

TypeScript decides whether the argument may be left out on the signature
*before* it instantiates it. Jack Williams explained this in #29131
(2018-12-23): "Checking for void parameters that can be elided is done prior
to generic instantiation". In TypeScript 6.0.3, `chooseOverload` calls
`hasCorrectArity` on the uninstantiated candidate, and `hasCorrectArity`
accepts a missing argument only if `filterType(type, acceptsVoid)` keeps
something of the parameter's type. For a parameter of type `T` it does not.
microsoft/TypeScript#39600 and #43820 were closed as the same behaviour.

The omission therefore works only where the signature is already
instantiated: a call through a value whose type is an instantiation
(`declare const h: H<void>; h()`, `i.m()`, `new Emitter<void>().emit()`,
`new Promise<void>(resolve => resolve())`), or after an instantiation
expression (`const g = f<void>; g()`). It does not work at a direct call that
supplies the type argument, nor for a function's own type parameter default.

## Minimal reproduction

```ts
declare function resolve<T>(value: T, options?: { delay: number }): void;
resolve<void>(); //          TS2554, yet the PR's documentation lists it as correct

declare function retry<T>(value: T, attempts?: number): void;
retry<void>(undefined); //   compiles, but void adds nothing over undefined; not reported

declare function printLater<T = void>(value: T): void;
printLater(); //             TS2554: the default doesn't make the argument optional
```

`experiments/datasets/void-omission/probe.ts` marks every call with what the
compiler reports. `experiments/scripts/void-omission.sh` checks it with all
three compilers. `results/raw/correctness/void-omission.log` shows that all
three report errors on exactly the five marked lines (32, 35, 40, 43, 48).

## Consequence for PR #13433

R3 is applied to the type parameters of the called signature itself, so at a
direct call `f<void>(...)` it accepts `void` although no call of `f` can leave
the argument out. At such calls the missing report is low risk: either the
argument is left out and TypeScript reports TS2554 anyway, or it is passed
explicitly and `void` behaves as `undefined`. What is wrong is the rationale
in the PR's documentation and tests:

- the documentation's correct example `resolve<void>();` does not compile;
- the valid tests `spread<void>();` (TS2555) and `emit<void>('done');`
  (TS2554) do not compile either. Four other valid tests of the PR pass
  `undefined` explicitly, for example `retry<void>(undefined)`
  (`results/raw/correctness/use-site-omission-changed-tests.txt`);
- for the upstream tests `declare function functionDeclaration1<T = void>(arg: T): void`
  and `const arrowGeneric1 = <T = void,>(arg: T) => {}`, the baseline
  accepted the default for a syntactic reason (it allowed `void` in every
  type argument and default). The PR keeps them valid through R3, but no call
  can omit `arg`.

In the correctness suite, cases C4, C5 and C19 (direct calls) are false
negatives of v2.0.0 for this reason. C15 is one too, together with D2: only
the combination of the D2 and D3 corrections reports it (`v2.0.0-allfixes`).

## Prototype correction

`proposed-fix.patch` (against v2.0.0) is a prototype, not a recommendation to
merge. It records a separate use, `ownParameter`, for a last required
parameter of a signature that declares the type parameter itself (or of a
constructor of the class that declares it). The use counts as meaningful
everywhere except at the type arguments of a call, `new` or tagged template
expression of that signature, and except for the signature's own defaults.
A type alias, interface or class instantiated with `void` keeps the
exception, because its members are instantiated.

Verification (`verify-correction.sh experiments/regression/use-site-omission`,
log `results/raw/correctness/verify-use-site-omission.log`):

| Step | Result |
|---|---|
| 1. unmodified v2.0.0 tests (both rule test files) | 384 passed |
| 2. with the new tests, without the correction | 4 failed, 389 passed (the 4 new invalid cases) |
| 3. with the correction, classic | **11 failed**, 382 passed |
| 4. tsgo backend | 11 failed, 378 passed, 4 skipped |
| 5. tsrs backend | 11 failed, 378 passed, 4 skipped |
| 6. typecheck with TypeScript 6.0.3 and 7.1.0-dev | exit 0, exit 0 |
| 7. prettier | passes |

The 11 failures are existing tests whose expectation encodes the omission
assumption (`results/raw/correctness/use-site-omission-changed-tests.txt`):
five valid tests of the PR and one JSDoc valid test of the PR become
reports; two valid tests from the upstream baseline (`functionDeclaration1`,
`arrowGeneric1`) become reports; and three invalid baseline tests
(`<T extends void = void>(arg: T)`) receive a second report, on the default.
The prototype would therefore require changing upstream tests that predate
the PR. That is a behaviour change for maintainers to decide on, and it is
why the prototype is not proposed as a fix to the PR.

## Trade-offs and options

1. **Correct the documentation and tests only.** Replace the examples that
   don't compile with ones that do (a call through an instantiated type, as
   in long-lazuli's `mutation.mutate()`), and state that the exception
   follows TypeScript's rule for instantiated signatures. No change in
   behaviour.
2. **Adopt the use-site distinction** of the prototype. This reports
   `retry<void>(undefined)` and function-level `<T = void>(arg: T)` defaults,
   and changes the 11 tests above.
3. **Keep both behaviours behind TypeScript's own semantics.** If
   microsoft/TypeScript#29131 is ever fixed, option 2 would turn into false
   positives, while the PR's current behaviour would become exact. Option 1
   doesn't depend on #29131.

A maintainer's open pull request points the same way: typescript-eslint#13228
(JoshuaKGoldberg, open, head `65cdbdca6e39`) moves
`function printArg<T = void>(arg: T) {}` from the documentation's incorrect
examples to its correct ones. The baseline listed it as incorrect but did not
report it (`evidence/github/raw/pr-13228-files.json`). Option 2 would report
it.

The report recommends option 1 for the PR, and records option 2 as future
work that depends on #29131 and on the maintainers' view (report
Section 15.3).
