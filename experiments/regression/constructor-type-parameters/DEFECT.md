# D2. Type arguments of `new` are unresolved when the class declares a constructor

Status: confirmed on `void-analysis-v1.0.0` through `void-analysis-v2.0.0`
(PR #13433 head `7e62194e0f5b3c62c510092b26286acbb96424b5`), and in upstream
`no-unnecessary-type-arguments` at the baseline
`05c212380516fd1d20a0cbbbee95b5ae09e256f3`, from which the PR moved the code.
Not reported upstream: the related upstream issue #7042 is about a
different false positive (`evidence/github/raw/related/issue-7042.json`).
Report section: 11.4.

## Minimal reproduction

```ts
class Box<T> {
  value!: T;
  constructor(label: string) {}
}
const box = new Box<void>('label'); // v2.0.0: no report

class Bare<T> {
  value!: T;
}
const bare = new Bare<void>(); //       v2.0.0: reported
```

`T` is used only as the type of a property in both classes, so `void` has no
meaningful use in either. v2.0.0 reports `Bare<void>` but not `Box<void>`.

## Cause

`getTypeParametersFromCall` (`util/getTypeParametersForTypeArguments.ts`,
line 95 at v2.0.0) finds the type parameters that receive a call's type
arguments from `checker.getResolvedSignature(node).getDeclaration()`. For a
`new` expression of a class that declares a constructor, that declaration is
the `ConstructorDeclaration`, which declares no type parameters: the class
does. The function then returns `undefined` and the rule treats the type
arguments as unresolved, which it accepts. A class without a constructor has
no declaration for its implicit construct signature, so the code falls back
to the type of the expression and resolves the class's type parameters.

The baseline's `no-unnecessary-type-arguments` has the same code (line 200
at `05c212380`), with `sigDecl.typeParameters` in place of
`getDeclaredTypeParameters(sigDecl)`, and so the same false negative:

```text
results/raw/correctness/constructor-unnecessary-type-arguments.txt
baseline         class without a constructor          4:17 unnecessaryTypeParameter
baseline         class with a constructor             (none)
baseline         class with a constructor parameter   (none)
baseline         function (control)                   2:13 unnecessaryTypeParameter
```

(`experiments/regression/constructor-type-parameters/unnecessary-type-arguments.mts`
lints `class C<T = number> ... new C<number>()`, where the type argument
equals the default.)

## Proposed correction

`proposed-fix.patch` (against v2.0.0):

```ts
  // A constructor doesn't declare type parameters: its class does.
  return getDeclaredTypeParameters(
    ts.isConstructorDeclaration(sigDecl) ? sigDecl.parent : sigDecl,
  );
```

`proposed-tests.patch` adds the three valid and two invalid cases of
`tests.json`.

Trade-off: the function is shared, so the correction also changes
`no-unnecessary-type-arguments`, which then reports `new C<number>()` when
`number` is `C`'s default and `C` declares a constructor (the `v2.0.0-ctorfix`
rows of the file above). That is the rule's documented intent, but it is a
behaviour change of a second rule and would need its own tests and a mention
in the changelog; it is not part of the PR.

## Verification

`verify-correction.sh experiments/regression/constructor-type-parameters`,
log `results/raw/correctness/verify-constructor-type-parameters.log`:

| Step | Result |
|---|---|
| 1. unmodified v2.0.0 tests (both rule test files) | 384 passed |
| 2. with the new tests, without the correction | 2 failed, 387 passed (the 2 new invalid cases) |
| 3. with the correction, classic | 389 passed |
| 4. tsgo backend | 385 passed, 4 skipped |
| 5. tsrs backend | 385 passed, 4 skipped |
| 6. typecheck with TypeScript 6.0.3 and 7.1.0-dev | exit 0, exit 0 |
| 7. prettier | passes |

No existing test of either rule changes outcome (the 73
`no-unnecessary-type-arguments` tests included). In the correctness suite
the correction turns case H8 from a false negative into a true positive and
changes no other case.

## Addendum (2026-12-20T18:11:25Z): independently reported in review

After this write-up, the reviewer hoanle0126 reported the same defect on
PR #13433, in review 6430338996 (submitted 2026-12-20T13:09:18Z), comment
https://github.com/typescript-eslint/typescript-eslint/pull/13433#discussion_r4993096827
(`evidence/github/raw/review-snapshot-2026-12-20T18-11Z/`). The statement
"Not reported upstream" above describes the state before that review. The
public report is the reviewer's; this file's earlier local creation time
cannot be verified by others. The review's other findings are listed in
report Section 11.7 and `results/raw/review/README.md`.
