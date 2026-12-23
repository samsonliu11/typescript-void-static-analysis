# Reproduction of the review's reported symptoms (report Section 11.7)

The four review comments of hoanle0126 on pull request #13433 (review
6430338996, submitted 2026-12-20T13:09:18Z, saved in
`evidence/github/raw/review-snapshot-2026-12-20T18-11Z/`) report five
potential defects, R1 to R5 (RV1 to RV5 in the report, whose own reference
semantics has rules R1 to R8). The findings are the reviewer's. This directory
only records whether their *symptoms* reproduce on the builds of this study.
It contains no root-cause analysis and no corrections: those belong to the
pull request's author and are future work for this report (a possible
`v2.1.0` milestone).

## Files

| File | Produced by | Content |
|---|---|---|
| `review-symptoms.json` | `experiments/scripts/review-symptoms.mts tsc,baseline,v2.0.0,v2.0.0-allfixes` | 15 cases (R1a–R5b, including controls) on four builds; outcome, agreement with the expected outcome, the compiler's diagnostics, the reports, the autofix output and, for R1, the checker's printed type of the alias before and after the fix |
| `r5-iterative-probe.txt` | `experiments/scripts/r5-iterative-probe.mts 3000` | walk of the R5 type with the compiler API only, iteratively |
| `r5-stack-size.txt` | `experiments/scripts/r5-stack-size.sh` | case R5a on v2.0.0 with four V8 stack sizes |

Both were last generated on 2026-12-20 between 22:47:28Z and 22:52:49Z, with
Node.js v25.9.0 and TypeScript 6.0.3 (compiler API), from builds made with
`experiments/scripts/build-variants.sh` (fixed commits, `git archive`).
**Machine load:** the load average was 147.61 / 47.82 / 19.38 at the start,
because other CPU-heavy tests were running on the same machine.
The `seconds` fields are therefore not performance measurements; only the
outcomes are used.

Absolute paths on the build machine are reduced to file names in
`stderrHead` and `bottomFrames`.

## Method

Every case runs in its own child process (`spawnSync`, 60 s timeout,
`--stack-trace-limit=100000`), so that a crash in one case cannot affect the
others. The pseudo-build `tsc` only type-checks the case's files. A case
*agrees* when its outcome equals the expected one; for R5a the expectation is
that the rule *terminates* (any report or none).

## Observations

- **R1 (`no-unnecessary-type-arguments`, `typeof import()`):** v2.0.0 reports
  `typeof import('./mod').make<string>` and the autofix removes `<string>`.
  The checker then prints the alias `Made` as `<T = string>(value: T) => T`
  instead of `(value: string) => string`, so the fix changes the type. The
  same holds with a qualified name (R1b). The controls behave as expected:
  `import('./mod').Box<string>` is still reported (the meaning stays
  `Box<string>`), and `typeof make<string>` is not reported. The baseline
  reports none of these.
- **R2 (explicit constructor):** v2.0.0 misses `new Box<void>(undefined, 'a')`
  when the class declares a constructor (a false negative); the implicit
  constructor control is reported. This is the same defect as the report's D2,
  and the D2 prototype correction (`v2.0.0-allfixes`) reports it.
- **R3 (arrow-function class fields):** v2.0.0 reports `void` for a type
  parameter used only in an arrow-function field's return type or as its only
  parameter, where the equivalent methods are accepted (false positives). A data
  field control is reported, as expected.
- **R4 (position-insensitive visited set):** with an inferred return type
  `{ set: (x: T | null, label: string) => {}, read: () => this.v }`, v2.0.0
  reports `void`; with the two members in the reverse order it does not. The
  outcome depends on the member order.
- **R5 (recursive mapped type):** for
  `type Outer<T> = { a: { [K in 'x']: Outer<{ [P in K]: T }>['a'] } }` and a
  method returning `Outer<T>['a']`, v2.0.0 and v2.0.0-allfixes end with
  `RangeError: Maximum call stack size exceeded`, thrown inside TypeScript's
  `instantiateType` while the rule visits the inferred return type.
  `tsc` checks the file with no diagnostics and the baseline lints it. A
  finite 60-level nesting (R5b) terminates.

### R5: what the probe adds

`r5-iterative-probe.txt` walks the same return type without recursion: at
each level it takes the first property and calls `getTypeOfSymbol`. All 3,000
levels returned a **new type object** (3,001 distinct objects), each printed
with the same 91 characters, in about 0.01 ms per level, and the walk ended
without an error. So TypeScript alone instantiates the type one level at a
time without overflowing, and a visited set keyed by type identity, like the
rule's, never sees a repeated type on this walk.

Not explained: the recorded stack at the overflow has only 45 frames (18 in
`typescript.js`, 6 in `getTypeParameterUses.js`, 5 in other rule files,
16 others), although the runs set `--stack-trace-limit=100000`; why the
recorded stack is so short was not established. Raising V8's stack size (`--stack-size` 400, 984, 2000
and 3800 KiB, `r5-stack-size.txt`, made by `experiments/scripts/r5-stack-size.sh`
at 22:53:47Z–22:54:14Z under the same load) did not avoid the overflow; the
times in that file are not comparable because of the load. Which code
consumes the stack was not established either.
