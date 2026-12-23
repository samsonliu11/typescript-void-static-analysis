# Review comments on PR #13433 (verbatim)

Observed 2026-12-20T18:11:25Z with `gh api` (read-only). One review (id 6430338996, state COMMENTED, submitted 2026-12-20T13:09:18Z) by reviewer `hoanle0126` on commit 7e62194e0f5b3c62c510092b26286acbb96424b5, with four review comments:

## Thread 1: `packages/eslint-plugin/src/rules/no-unnecessary-type-arguments.ts` line 109

- Comment id: 4993096823
- URL: https://github.com/typescript-eslint/typescript-eslint/pull/13433#discussion_r4993096823
- Created: 2026-12-20T13:09:18Z

Body:

> For `typeof import('./mod').make<string>`, the type arguments sit on the inner `TSImportType` inside a `TSTypeQuery`, so this guard misses it. That causes the rule to autofix away `<string>` and turn the specialized function back into a generic one.

## Thread 2: `packages/eslint-plugin/src/util/getTypeParametersForTypeArguments.ts` line 106

- Comment id: 4993096827
- URL: https://github.com/typescript-eslint/typescript-eslint/pull/13433#discussion_r4993096827
- Created: 2026-12-20T13:09:18Z

Body:

> When `Box` declares a `constructor`, `sig?.getDeclaration()` returns the constructor declaration instead of nothing. That skips the class type-parameter fallback and leaves `new Box<void>(undefined, 'a')` unreported.

## Thread 3: `packages/eslint-plugin/src/rules/no-invalid-void-type-utils/getTypeParameterUses.ts` line 179

- Comment id: 4993096829
- URL: https://github.com/typescript-eslint/typescript-eslint/pull/13433#discussion_r4993096829
- Created: 2026-12-20T13:09:18Z

Body:

> Skipping initializers here causes false positives on arrow-function class fields like `get = (): T => this.value` or `emit = (payload: T): void => {}`, whereas an equivalent method declaration passes.

## Thread 4: `packages/eslint-plugin/src/rules/no-invalid-void-type-utils/getTypeParameterUses.ts` line 335

- Comment id: 4993096832
- URL: https://github.com/typescript-eslint/typescript-eslint/pull/13433#discussion_r4993096832
- Created: 2026-12-20T13:09:18Z

Body:

> `visited` doesn't account for `position`, so if an interned type like `T | null` is seen first in a non-last parameter and later in a return type, it gets skipped and causes an order-dependent false positive. Also, without a depth cap, expanding recursive inline mapped types bypass `visited` and overflow the stack.
