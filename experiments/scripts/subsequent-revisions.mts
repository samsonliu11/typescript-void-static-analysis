// Evaluates the revisions made after bd0fe74d3 on three sets of programs: 36
// class fields with an initializer, finite inferred types around the limits of
// the search, and inferred types that expand without end. `expect` follows the
// reference semantics R. The programs were written by the author while the
// revisions were developed; they are not part of the 97 cases of the suite.
//
// Usage: node --experimental-strip-types subsequent-revisions.mts cases <variant,...> <out.json>
//        node --experimental-strip-types subsequent-revisions.mts depth <variant,...> <out.json>
//        node --expose-gc --max-semi-space-size=512 --experimental-strip-types subsequent-revisions.mts cost <variant,...> <out.json> [rounds]
//
// `cases` records the decision of every variant, and for each stack overflow
// whether the innermost frames belong to TypeScript or to the rule. v2.0.0 has
// no limit, so its endless cases run in processes of their own with a heap of
// 1024 MB, which some of them exhaust. `depth` compiles finite nested calls of
// growing depth without any rule, and then lints them, to tell overflows of the
// compiler from those of the rule; each step has a process of its own. `cost`
// measures the time of one lint with a new program and the heap it allocates;
// the large semi-space keeps the garbage collector from running during a lint.
import { spawnSync } from 'node:child_process';
import * as fs from 'node:fs';
import * as path from 'node:path';

import { compilerDiagnostics, createProgram, environment, lint, loadRule, parse } from './lib/harness.mts';

interface Case {
  id: string;
  set: 'endless' | 'fields' | 'finite' | 'many-fields';
  description: string;
  expect: 'accept' | 'ends' | 'report';
  code: string;
}

const list = (n: number, make: (i: number) => string) => Array.from({ length: n }, (_, i) => make(i));

// 1. Class fields with an initializer.
const { preamble, fields } = JSON.parse(fs.readFileSync(path.join(import.meta.dirname, '../regression/field-shapes.json'), 'utf8'));
const fieldCases: Case[] = fields.map((f: any) => ({
  id: f.id, set: 'fields', description: f.description, expect: f.expect,
  code: `${preamble}class X<T> { value!: T; ${f.body} }\ntype A = X<void>;`,
}));

// 2. Finite types. `sink` uses T only in a parameter that callers cannot leave
// out, so `Holder<void>` must be reported unless a member makes void meaningful.
const wrap = 'declare function wrap<W>(value: W): { inner: W };';
const holder = (declarations: string, members: string, body: string) =>
  `${declarations}\nclass Holder<T> { value!: T; ${members} sink!: (value: T, label: string) => void;\n make() { return ${body}; } }\ntype A = Holder<void>;`;
const properties = (n: number) => list(n, i => `p${i}!: { k${i}: ${i} };`).join(' ');
const wrappers = (n: number) => list(n, d => `declare function w${d}<W>(value: W): { i${d}: W };`).join('\n');
const sideBySide = (n: number) =>
  holder(wrap, properties(n - 1), `{ ${list(n - 1, i => `a${i}: wrap(this.p${i})`).concat('z: wrap(this.sink)').join(', ')} }`);
const nested = (n: number) => holder(wrap, '', `${'wrap('.repeat(n)}this.sink${')'.repeat(n)}`);
const twoLevels = (members: string[]) =>
  `{ ${members.filter((_, i) => i % 2).join(', ')}, more: { ${members.filter((_, i) => !(i % 2)).join(', ')} }, z: this.sink }`;
const doubling = (n: number) =>
  list(n, i =>
    i === n - 1
      ? `declare function c${i}<X>(value: X): { end: X };`
      : `declare function c${i}<X>(value: X): { a: ReturnType<typeof c${i + 1}<{ l: X }>>; b: ReturnType<typeof c${i + 1}<{ r: X }>> };`,
  ).join('\n');
const finite: [string, Case['expect'], string][] = [
  ...[49, 50, 51, 100, 500, 1000, 1002].map(n => [`${n} types side by side`, 'report', sideBySide(n)] as [string, 'report', string]),
  ...[50, 51, 100, 500].map(n => [`${n} types nested`, 'report', nested(n)] as [string, 'report', string]),
  ['49 types from each of 25 declarations, one level', 'report', holder(wrappers(25), properties(49), `{ ${list(25, d => list(49, i => `a${d}_${i}: w${d}(this.p${i})`).join(', ')).join(', ')}, z: this.sink }`)],
  ['49 types from each of 25 declarations, two levels', 'report', holder(wrappers(25), properties(49), twoLevels(list(25 * 49, k => `a${k}: w${Math.floor(k / 49)}(this.p${k % 49})`)))],
  ['80 types from one declaration, two levels', 'report', holder(wrap, properties(80), twoLevels(list(80, i => `a${i}: wrap(this.p${i})`)))],
  ['doubling chain of 6 declarations, 63 types', 'report', holder(doubling(6), '', 'c0(this.sink)')],
  ['doubling chain of 9 declarations, 511 types', 'report', holder(doubling(9), '', 'c0(this.sink)')],
  ['80 types from one declaration beside a valid use', 'accept', holder(wrap, `${properties(80)} get(): T { return this.value; }`, `{ ${list(80, i => `a${i}: wrap(this.p${i})`).join(', ')}, z: 1 }`)],
];

// 3. Types that expand without end. The analysis must end; void is accepted
// because the use of T cannot be determined.
const nest = 'declare function nest<X>(value: X): { inner: ReturnType<typeof nest<[X]>> };';
const branching = (n: number) =>
  `declare function nest<X>(value: X): { ${list(n, i => `k${i}: ReturnType<typeof nest<{ k${i}: X }>>`).join('; ')} };`;
const ring = (n: number) =>
  list(n, i => `declare function n${i}<X>(value: X): { inner: ReturnType<typeof n${(i + 1) % n}<[X]>> };`).join('\n');
const endless: [string, string][] = [
  ['one declaration', holder(nest, '', 'nest(this.value)')],
  ['one declaration, mapped type', holder("declare function nest<X>(value: X): { [K in 'inner']: ReturnType<typeof nest<[X]>> };", '', 'nest(this.value)')],
  ...[2, 6, 26].map(n => [`one declaration with ${n} branches`, holder(branching(n), '', 'nest(this.value)')] as [string, string]),
  ...[10, 160].map(n => [`ring of ${n} declarations`, holder(ring(n), '', 'n0(this.value)')] as [string, string]),
  ['doubling chain of 40 declarations', holder(doubling(40), '', 'c0(this.sink)')],
  ['60 methods of one class', `${nest}\nclass Holder<T> { value!: T; ${list(60, i => `m${i}() { return nest({ k${i}: this.value }); }`).join(' ')} }\ntype A = Holder<void>;`],
  ['100 classes', list(100, i => `declare function nest${i}<X>(value: X): { inner: ReturnType<typeof nest${i}<[X]>> };\nclass H${i}<T> { value!: T; make() { return nest${i}(this.value); } }\ntype A${i} = H${i}<void>;`).join('\n')],
];

// 4. Classes with many fields whose types come from one declaration.
const manyFields = (n: number, usesThis: boolean) =>
  `declare function ref<X>(value: X): { current: X };\nclass Store<T> { n = 1; value!: T;\n${list(n, i => `  f${i} = ref({ k${i}: ${i}${usesThis ? ', x: this.n' : ''} });`).join('\n')}\n}\ntype A = Store<void>;`;

const cases: Case[] = [
  ...fieldCases,
  ...finite.map(([description, expect, code], i) => ({ id: `N${i + 1}`, set: 'finite' as const, description, expect, code })),
  ...endless.map(([description, code], i) => ({ id: `E${i + 1}`, set: 'endless' as const, description, expect: 'ends' as const, code })),
  ...[true, false].flatMap(usesThis =>
    [49, 50, 51, 60].map(n => ({
      id: `M${n}${usesThis ? 'a' : 'b'}`, set: 'many-fields' as const, expect: 'report' as const,
      description: `${n} fields whose initializers ${usesThis ? 'mention' : 'do not mention'} this`, code: manyFields(n, usesThis),
    })),
  ),
];

const [mode, variantArg, out, roundsArg] = process.argv.slice(2); // mode `one`: <variant> <case>
const variants = variantArg.split(',');
const rules = Object.fromEntries(variants.filter(v => v !== 'tsc').map(v => [v, loadRule(v)]));
const fileName = '/virtual/subsequent/file.ts';
const write = (results: unknown) =>
  fs.writeFileSync(out, `${JSON.stringify({ environment: environment(), results }, null, 1)}\n`);

/** Runs `run`; a stack overflow gives the origin of its innermost ten frames. */
function guarded<R>(run: () => R): R | { overflow: { rule: number; typescript: number } } {
  const limit = Error.stackTraceLimit;
  Error.stackTraceLimit = 10;
  try {
    return run();
  } catch (error) {
    if (!/Maximum call stack/.test(String(error))) {
      throw error;
    }
    const frames = String((error as Error).stack).split('\n').filter(l => l.trimStart().startsWith('at '));
    return { overflow: { rule: frames.filter(l => l.includes('no-invalid-void')).length, typescript: frames.filter(l => l.includes('/typescript/lib/')).length } };
  } finally {
    Error.stackTraceLimit = limit;
  }
}

const decide = (c: Case, v: string) =>
  guarded(() => {
    const program = createProgram({ [fileName]: c.code });
    return lint(c.code, fileName, parse(c.code, fileName, program), rules[v]).length ? 'report' : 'accept';
  });
const heapMb = 1024;
function decideInProcess(c: Case, v: string) {
  const args = ['--no-warnings', '--experimental-strip-types', `--max-old-space-size=${heapMb}`, import.meta.filename, 'one', v, c.id];
  const child = spawnSync(process.execPath, args, { encoding: 'utf8' });
  if (child.status === 0) {
    return JSON.parse(child.stdout);
  }
  if (!/heap out of memory/.test(child.stderr)) {
    throw new Error(child.stderr);
  }
  return { heapExhaustedMb: heapMb };
}

const deep = (n: number): Case => ({ id: `D${n}`, set: 'finite', description: `${n} types nested`, expect: 'report', code: nested(n) });
if (mode === 'one') {
  const c = cases.find(x => x.id === out) ?? deep(Number(out.slice(1)));
  const result = variantArg === 'tsc'
    ? guarded(() => compilerDiagnostics(createProgram({ [fileName]: c.code }), fileName).map(d => d.code))
    : decide(c, variantArg);
  console.log(JSON.stringify(result));
} else if (mode === 'depth') {
  write(
    [100, 250, 500, 750, 1000, 1500, 2000, 3000].map(n => {
      const outcomes = Object.fromEntries(['tsc', ...variants].map(v => [v, decideInProcess(deep(n), v)]));
      console.log(`${n} types nested: ${JSON.stringify(outcomes)}`);
      return { nested: n, outcomes };
    }),
  );
} else if (mode === 'cases') {
  write(
    cases.map(c => {
      const compiler = guarded(() => compilerDiagnostics(createProgram({ [fileName]: c.code }), fileName).map(d => d.code));
      const outcomes = Object.fromEntries(
        variants.map(v => [v, (c.set === 'endless' && v === 'v2.0.0' ? decideInProcess : decide)(c, v)]),
      );
      const show = (o: unknown) => (typeof o === 'string' ? o : JSON.stringify(o));
      console.log(`${c.id.padEnd(5)} ${c.set.padEnd(11)} expected ${c.expect.padEnd(6)} tsc ${show(compiler)}  ${variants.map(v => `${v} ${show(outcomes[v])}`).join(', ')}  ${c.description}`);
      const { code, ...rest } = c;
      return { ...rest, ...(c.set === 'fields' ? { code } : { characters: code.length }), compiler, outcomes };
    }),
  );
} else {
  const rounds = Number(roundsArg ?? 9);
  const chosen = cases.filter(c => c.set === 'endless' || ['N3', 'N5', 'N10', 'N12'].includes(c.id));
  const quantile = (a: number[], p: number) => [...a].sort((x, y) => x - y)[Math.min(a.length - 1, Math.floor(a.length * p))];
  write(
    chosen.map(c => {
      const ms: Record<string, number[]> = {}, heap: Record<string, number[]> = {};
      for (let round = -2; round < rounds; round++) {
        // Every variant takes every place in the order.
        for (let k = 0; k < variants.length; k++) {
          const v = variants[(k + round + 2) % variants.length];
          const program = createProgram({ [fileName]: c.code });
          const parsed = parse(c.code, fileName, program);
          globalThis.gc!();
          const before = process.memoryUsage().heapUsed;
          const start = performance.now();
          lint(c.code, fileName, parsed, rules[v]);
          const time = performance.now() - start;
          const growth = process.memoryUsage().heapUsed - before;
          if (round >= 0) {
            (ms[v] ??= []).push(time);
            (heap[v] ??= []).push(growth / 1e6);
          }
        }
      }
      console.log(`${c.id.padEnd(5)} ${c.description}: ${variants.map(v => `${v} ${quantile(ms[v], 0.5).toFixed(1)} ms, ${quantile(heap[v], 0.5).toFixed(1)} MB`).join(' | ')}`);
      return { id: c.id, description: c.description, ms, heapGrowthMb: heap };
    }),
  );
}
