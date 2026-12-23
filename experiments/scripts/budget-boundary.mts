// What the budget of 50 expansions per declaration costs and saves (report
// Section 14.4). It measures the counting build bd0fe74d3-budget, whose budget
// VOID_BUDGET sets, in one process per budget, and v2.0.0, which has none.
//
//   side by side  a return type with n types from one declaration, next to
//                 each other
//   nested        a return type with n types from one declaration, each
//                 inside the previous one
//   endless       types that expand without end: the case R5a of the review,
//                 and rings of k functions that expand into one another
//
// In the first two, the type parameter is only used in a parameter that
// callers cannot leave out, so a report is expected for every n. For the
// endless types, the analysis must end; the counters say after how much work.
// Every program must compile: sizes that TypeScript itself rejects as
// excessively deep (TS2589) are left out of `nested`.
//
// Usage: node --experimental-strip-types budget-boundary.mts <out.json>
import { spawnSync } from 'node:child_process';
import * as fs from 'node:fs';

import { compilerDiagnostics, createProgram, environment, lintSnippet, loadRule } from './lib/harness.mts';

const sink = 'declare function sink<U, K>(value: U, key: K): { set: (value: U, key: K) => void };\n';
const call = "\nexport const made = make<void>(undefined, 'a');\n";
const shapes: Record<string, (n: number) => string> = {
  'side by side': n =>
    `${sink}function make<T>(value: T, label: string) {\n  return {\n${Array.from({ length: n }, (_, i) => `    p${i}: sink(value, ${i} as const),`).join('\n')}\n  };\n}${call}`,
  // The innermost type comes from another declaration, so n types of wrap.
  nested: n =>
    `${sink}declare function wrap<U>(inner: U): { inner: U };\nfunction make<T>(value: T, label: string) {\n  return ${'wrap('.repeat(n)}sink(value, 0)${')'.repeat(n)};\n}${call}`,
};
const ring = (k: number) =>
  `${Array.from(
    { length: k },
    (_, i) => `declare function f${i}<X>(value: X): { [K in 'inner']: ReturnType<typeof f${(i + 1) % k}<[X]>> };`,
  ).join('\n')}\nfunction make<T>(value: T, label: string) {\n  return f0(value);\n}${call}`;
const SIZES: Record<string, number[]> = { 'side by side': [1, 10, 11, 49, 50, 51, 100, 200, 201], nested: [1, 10, 11, 49, 50, 51] };
const RINGS = [1, 2, 10, 40];
const BUDGETS = [10, 50, 200];
const fileName = '/virtual/budget/file.ts';

if (process.argv[2] === '--child') {
  const rule = loadRule(process.argv[3]);
  const counters = () => (globalThis as any).__voidBudgetCounters as Record<string, number> | undefined;
  const run = (shape: string, n: number, code: string) => {
    if (counters()) {
      Object.keys(counters()!).forEach(k => (counters()![k] = 0));
    }
    let outcome: string;
    try {
      outcome = lintSnippet(code, rule, undefined, true, fileName).length ? 'report' : 'accept';
    } catch (error) {
      outcome = error instanceof RangeError || /call stack/.test(String(error)) ? 'stack overflow' : `error: ${String(error).split('\n')[0]}`;
    }
    return { shape, n, outcome, counters: counters() && { ...counters() } };
  };
  const results = [
    ...Object.entries(shapes).flatMap(([shape, make]) => SIZES[shape].map(n => run(shape, n, make(n)))),
    ...RINGS.map(k => run('endless', k, ring(k))),
  ];
  process.stdout.write(JSON.stringify(results));
} else {
  const builds = [{ build: 'v2.0.0', budget: undefined }, ...BUDGETS.map(budget => ({ build: 'bd0fe74d3-budget', budget }))];
  const runs = builds.map(({ build, budget }) => {
    const child = spawnSync(process.execPath, [...process.execArgv, process.argv[1], '--child', build], {
      encoding: 'utf8', env: { ...process.env, ...(budget ? { VOID_BUDGET: String(budget) } : {}) }, maxBuffer: 1 << 26,
    });
    if (child.status !== 0) {
      throw new Error(child.stderr);
    }
    return { build, budget: budget ?? null, results: JSON.parse(child.stdout) };
  });
  const diagnostics = [
    ...Object.entries(shapes).flatMap(([shape, make]) => SIZES[shape].map(n => ({ shape, n, code: make(n) }))),
    ...RINGS.map(k => ({ shape: 'endless', n: k, code: ring(k) })),
  ].map(({ shape, n, code }) => ({ shape, n, diagnostics: compilerDiagnostics(createProgram({ [fileName]: code }), fileName) }));
  fs.writeFileSync(process.argv[2], `${JSON.stringify({ environment: environment(), diagnostics, runs }, null, 1)}\n`);
  for (const d of diagnostics) {
    console.log(`tsc ${d.shape} ${d.n}: ${d.diagnostics.map(x => `TS${x.code}`).join(' ') || 'no diagnostics'}`);
  }
  for (const r of runs) {
    for (const x of r.results) {
      console.log(`${r.build} budget ${r.budget} ${x.shape} ${x.n}: ${x.outcome}${x.counters ? ` expanded ${x.counters.expandedTypes}, most ${x.counters.mostPerDeclaration}, cut off ${x.counters.cutOffs}, pairs ${x.counters.visitedPairs}` : ''}`);
    }
  }
}
