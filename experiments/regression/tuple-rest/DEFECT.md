# D1. A required tuple rest parameter is treated as optional

Status: confirmed on `void-analysis-v1.2.0` through `void-analysis-v2.0.0`
(PR #13433 head `7e62194e0f5b3c62c510092b26286acbb96424b5`). Not reported
upstream; the PR is open and this finding has not been posted to it.
Report section: 11.3.

## Minimal reproduction

```ts
type Handler<T> = (value: T, ...args: [label: string]) => void;
type Result = Handler<void>; // v2.0.0: no report

declare const handle: Result;
handle(); //                 TS2554: Expected 2 arguments, but got 0.
handle(undefined, 'label'); // the only call shape TypeScript accepts
```

The same declaration without a rest parameter,
`type Handler<T> = (value: T, label: string) => void`, is reported by every
milestone from v1.0.0 on. Both declarations require exactly two arguments.

## Expected and actual behaviour

The rule accepts `void` for a type parameter used as the type of a
signature's *last required parameter*, because TypeScript lets callers leave
a trailing `void` argument out (TypeScript PR #27522, first released in
TypeScript 3.2). `value` is not the last required parameter here: the rest
parameter's type `[label: string]` requires one more argument, so a caller
can never leave `value` out, and `void` has no meaningful use. The rule
should report `Handler<void>`; v1.2.0 to v2.0.0 do not.

The behaviour agrees with the wording of the PR's documentation ("every
parameter after it is optional, has a default value, or is a rest
parameter") but not with the rationale the documentation gives for the
exception, which is that the argument can be omitted.

## Cause

`getLastRequiredParameter` (`getTypeParameterUses.ts`, line 496 at v2.0.0)
looks for the last parameter that `isOptionalParameter` (line 513) rejects.
`isOptionalParameter` treats every rest parameter as optional
(`node.dotDotDotToken != null`), whatever its type. A rest parameter whose
type is a tuple with a required element, or a union of such tuples,
requires arguments.

## Evidence

`experiments/scripts/tuple-rest.mts` compiles four calls of every shape with
`T = void` and `T = undefined` (TypeScript 6.0.3) and lints the use with every
variant: `results/raw/correctness/tuple-rest.json` and `tuple-rest.txt`.

| Shape | Rest parameter | `$()` with `T = void` | v1.0.0, v1.1.0 | v1.2.0 to v2.0.0 | Corrected |
|---|---|---|---|---|---|
| S1 | none (control) | ok | reported (false positive) | accepted | accepted |
| S2 | `[label: string]` | TS2554 | reported | **accepted** | reported |
| S3 | none, `label: string` (control) | TS2554 | reported | reported | reported |
| S4 | `[label?: string]` | ok | reported (false positive) | accepted | accepted |
| S5 | `string[]` | ok | reported (false positive) | accepted | accepted |
| S6 | `[]` | ok | reported (false positive) | accepted | accepted |
| S7 | `[string, ...number[]]` | TS2555 | reported | **accepted** | reported |
| S8 | `readonly [label: string]` | TS2554 | reported | **accepted** | reported |
| S9 | `[label: string] \| []` | ok | reported (false positive) | accepted | accepted |
| S10 | alias of `[label: string]` | TS2554 | reported | **accepted** | reported |
| S14 | interface method | TS2554 | reported | **accepted** | reported |
| S17 | `[label: string] \| [count: number]` | TS2345 | reported | **accepted** | reported |

S15, S16 and S18 (call expressions whose result has the same signature)
behave like S2. Two shapes stay unreported after the correction:

- S12, `(...args: [value: T, label: string])`: `T` is an element of the
  rest tuple, which the rule accepts as an element use (R2) before the
  parameter rule applies. Whether `void` is meaningful there is ambiguous
  (correctness case C10), so it is not counted as a defect.
- S13, `<T, A extends unknown[] = [label: string]>(value: T, ...args: A)`:
  the rest type is a type parameter, whose instantiation the declaration-level
  analysis does not see. A limitation of the design (report Section 14.2).

## Proposed correction

`proposed-fix.patch` (against v2.0.0): a rest parameter is optional unless its
type requires arguments. A type requires arguments if it is a tuple type
reference whose `target.minLength` is greater than zero
(`tsutils.isTupleTypeReference`), or a union whose every constituent
requires arguments. The parameter's type comes from
`checker.getTypeAtLocation` on the declaration, or from
`checker.getTypeOfSymbol` for the symbol-based path used by JSDoc
`@callback`s. `proposed-tests.patch` adds the eight invalid and five valid
cases of `tests.json`.

Trade-offs:

- The parameter check now needs the checker. It only runs during type-aware
  analysis, where the checker is already in use, and once per signature
  (results are cached per type parameter).
- `minLength` is a property of `ts.TupleType` that the public declaration
  file exposes; `isTupleTypeReference` comes from `ts-api-utils`, already a
  dependency of the plugin.
- A rest parameter whose type is a type parameter is still treated as
  optional (S13), which keeps such declarations accepted rather than
  reporting instantiations the rule cannot see.

## Verification

`verify-correction.sh experiments/regression/tuple-rest`, log
`results/raw/correctness/verify-tuple-rest.log`:

| Step | Result |
|---|---|
| 1. unmodified v2.0.0 tests (both rule test files) | 384 passed |
| 2. with the new tests, without the correction | 8 failed, 389 passed (the 8 new invalid cases) |
| 3. with the correction, classic | 397 passed |
| 4. tsgo backend | 393 passed, 4 skipped |
| 5. tsrs backend | 393 passed, 4 skipped |
| 6. typecheck with TypeScript 6.0.3 and 7.1.0-dev | exit 0, exit 0 |
| 7. prettier | passes |

No existing test changes outcome. In the correctness suite (report
Section 11.2) the correction turns case C6 from a false negative into a true
positive and changes no other case.
