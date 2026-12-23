# Real-world corpora: agreement with the per-declaration ground truth

1377 occurrences of `void` type arguments and defaults in 223 files; 27 receiving declarations and type parameters; 2 of them are ambiguous, with 3 occurrences between them, which are excluded from TP, FP, TN and FN.

| Variant | TP | FP | TN | FN | Ambiguous reported / accepted | Precision | Recall | Recall bound |
|---|---|---|---|---|---|---|---|---|
| baseline | 0 | 0 | 1316 | 58 | 0 / 3 | n/a | 0.000 | 0.000 |
| v1.0.0 | 58 | 40 | 1276 | 0 | 0 / 3 | 0.592 | 1.000 | 0.951 |
| v1.1.0 | 58 | 40 | 1276 | 0 | 0 / 3 | 0.592 | 1.000 | 0.951 |
| v1.2.0 | 58 | 0 | 1316 | 0 | 0 / 3 | 1.000 | 1.000 | 0.951 |
| v1.3.0 | 58 | 0 | 1316 | 0 | 0 / 3 | 1.000 | 1.000 | 0.951 |
| v2.0.0 | 58 | 0 | 1316 | 0 | 0 / 3 | 1.000 | 1.000 | 0.951 |
| v2.0.0-restfix | 58 | 0 | 1316 | 0 | 0 / 3 | 1.000 | 1.000 | 0.951 |
| v2.0.0-ctorfix | 58 | 0 | 1316 | 0 | 0 / 3 | 1.000 | 1.000 | 0.951 |
| v2.0.0-usesitefix | 58 | 0 | 1316 | 0 | 0 / 3 | 1.000 | 1.000 | 0.951 |
| v2.0.0-allfixes | 58 | 0 | 1316 | 0 | 0 / 3 | 1.000 | 1.000 | 0.951 |

Per declaration (occurrences, and how many each variant reports):

| Declaration | Index | Expect | Rule | Occurrences | baseline | v1.0.0 | v1.1.0 | v1.2.0 | v1.3.0 | v2.0.0 | v2.0.0-restfix | v2.0.0-ctorfix | v2.0.0-usesitefix | v2.0.0-allfixes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Generator<T, TReturn, TNext>: TReturn (`typescript/lib/lib.es2015.generator.d.ts:19`) | 1 | accept | R1 | 80 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Promise<T> (`typescript/lib/lib.es5.d.ts:1548`) | 0 | accept | R3 | 960 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| PromiseLike<T> (`typescript/lib/lib.es5.d.ts:1535`) | 0 | accept | R3 | 47 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| AsyncGenerator: TReturn (`typescript/lib/lib.es2018.asyncgenerator.d.ts:19`) | 1 | accept | R1 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| setTimeout<T = void> (`@types/node/timers/promises.d.ts:33`) | 0 | accept | R1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| setImmediate<T = void> (`@types/node/timers/promises.d.ts:47`) | 0 | accept | R1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| setInterval<T = void> (`@types/node/timers/promises.d.ts:72`) | 0 | accept | R1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Observable<T> (rxjs, not installed) (`None`) | 0 | ambiguous | unresolved | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| AsyncGenerator: TNext (`typescript/lib/lib.es2018.asyncgenerator.d.ts:19`) | 2 | accept | R2 | 19 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| MaybePromise<T> = T | Promise<T> (`nx/dist/src/project-graph/plugins/isolation/message-types.d.ts:11`) | 0 | accept | R4 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| __promisify__: <T = void>(value?: T) => Promise<T> (`vitest/dist/browser.d.ts:18`) | 0 | accept | R1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Assertion<R extends void | Promise<void> = void, T> (`vitest/dist/chunks/config.d.B3YV4t0O.d.ts:1755`) | 0 | accept | R1 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Awaitable<T> = T | PromiseLike<T> (`vitest/dist/chunks/config.d.B3YV4t0O.d.ts:217`) | 0 | accept | R4 | 49 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Generator<T, TReturn, TNext>: TNext (`typescript/lib/lib.es2015.generator.d.ts:19`) | 2 | accept | R2 | 23 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| TCallback<TData> = (error?, data?: TData) => void (`@jsonjoy.com/fs-node-utils/lib/types/misc.d.ts:17`) | 0 | report | none | 38 | 0 | 38 | 38 | 38 | 38 | 38 | 38 | 38 | 38 | 38 |
| CallbackCacheCache<T>: (err, result?: T): void (`webpack/types.d.ts:1527`) | 0 | report | none | 4 | 0 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 |
| CallbackCacheCacheFacade<T>: (err?, result?: null | T): void (`webpack/types.d.ts:1534`) | 0 | report | none | 2 | 0 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| CallbackWebpackFunction_2<T, R = void>: R (`webpack/types.d.ts:1554`) | 1 | accept | R1 | 14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| AsyncSeriesBailHook<T, R>: R (`tapable/tapable.d.ts:129`) | 1 | accept | R1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| SyncBailHook<T, R>: R (`tapable/tapable.d.ts:86`) | 1 | accept | R1 | 44 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| IEvent<T> (module) (`monaco-editor/esm/vs/editor/editor.api.d.ts:64`) | 0 | accept | R3 | 20 | 0 | 20 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| monaco.IEvent<T> (namespace) (`monaco-editor/monaco.d.ts:64`) | 0 | accept | R3 | 20 | 0 | 20 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| SyncBailHook<T, R>: R (`@rspack/lite-tapable/dist/index.d.ts:111`) | 1 | accept | R1 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| AsyncSeriesBailHook<T, R>: R (`@rspack/lite-tapable/dist/index.d.ts:132`) | 1 | accept | R1 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| AsyncSeriesHook<T, AdditionalOptions>: AdditionalOptions (`@rspack/lite-tapable/dist/index.d.ts:129`) | 1 | ambiguous | R1 (syntactic) | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Callback<E, T> = (error, result?: T) => void (`@rspack/lite-tapable/dist/index.d.ts:25`) | 1 | report | none | 7 | 0 | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 |
| CallbackCache<T> = (err?, result?: T) => void (`@rspack/core/dist/lib/Cache.d.ts:15`) | 0 | report | none | 7 | 0 | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 | 7 |

# Tests corpus: reports added and removed between variants

574 units (test snippets with their options, typed and untyped). A unit counts for a pair if both variants could run it.

| From | To | Units both ran | Units changed | Reports added | Reports removed |
|---|---|---|---|---|---|
| baseline | v2.0.0 | 467 | 124 | 44 | 100 |
| baseline | v1.0.0 | 183 | 81 | 72 | 37 |
| v1.0.0 | v1.1.0 | 221 | 24 | 6 | 18 |
| v1.1.0 | v1.2.0 | 221 | 33 | 1 | 36 |
| v1.2.0 | v1.3.0 | 221 | 0 | 0 | 0 |
| v1.3.0 | v2.0.0 | 221 | 0 | 0 | 0 |
| v2.0.0 | v2.0.0-restfix | 543 | 0 | 0 | 0 |
| v2.0.0 | v2.0.0-ctorfix | 543 | 0 | 0 | 0 |
| v2.0.0 | v2.0.0-usesitefix | 543 | 10 | 10 | 0 |
| v2.0.0 | v2.0.0-allfixes | 543 | 10 | 10 | 0 |

Units a variant could not run: baseline: {'config-error': 76}; v1.0.0: {'config-error': 70, 'requires-type-information': 252}; v1.1.0: {'config-error': 70, 'requires-type-information': 252}; v1.2.0: {'config-error': 70, 'requires-type-information': 252}; v1.3.0: {'config-error': 70, 'requires-type-information': 252}
