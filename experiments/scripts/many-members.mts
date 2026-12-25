// Evaluates the limits of the search of inferred types on classes with many
// members and on types from many declarations. The programs were written to
// reach or strain the limits and do not represent ordinary code, except the
// set `ordinary`. `expect` follows the reference semantics R.
//
// Usage: node --experimental-strip-types many-members.mts decide <build,...> <out.json> [part/parts]
//        node --experimental-strip-types many-members.mts random <build,...> <out.json> <seed> <classes>
//        node --experimental-strip-types many-members.mts cost <build,...> <out.json> <rounds> [id,...]
//        node --experimental-strip-types many-members.mts memory <build,...> <out.json> <rounds> [id,...]
//
// `decide` records the decision of every build. The boundary programs are
// also linted with their members in other orders, and `outcomes` then has every
// decision that occurred. A decision that takes longer than
// VOID_DECISION_LIMIT_MS (default: ten minutes) is given up and recorded as
// "not finished". `random` judges generated classes by
// fc90becff-limit-5000, the published search with a limit of 5,000 types per
// declaration instead of 50, which no generated class reaches; this is not an
// independent oracle. `cost` lints once per process, and the builds take turns
// in every round. It records
//   - the types and instantiations the checker creates during the lint, which
//     do not depend on the load of the machine;
//   - the CPU time and the elapsed time of the lint;
//   - the highest heap use seen before a collection or at the end, minus the
//     heap use before the lint, and the heap still in use after a collection;
//   - the largest resident set and, on macOS, the retired instructions of the
//     process. The build `none` makes the program without a lint, so its
//     values can be subtracted.
// `memory` is the same with a semi-space of 512 MB, so that the growth of the
// heap is all that the lint allocates; the times are then not comparable.
import { spawnSync } from 'node:child_process';
import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';
import * as v8 from 'node:v8';
import * as vm from 'node:vm';

import { compilerDiagnostics, createProgram, environment, lint, loadRule, parse } from './lib/harness.mts';

interface Program {
  id: string;
  set: 'adversarial' | 'boundary' | 'order' | 'ordinary' | 'shared' | 'total';
  description: string;
  expect: 'accept' | 'ends' | 'report';
  code: string;
  /** The same class with its members in other orders. */
  reordered: string[];
}

const list = (n: number, make: (i: number) => string) => Array.from({ length: n }, (_, i) => make(i));
const ref = 'declare function ref<X>(value: X): { current: X };';
// `sink` uses T only in a parameter that callers cannot leave out, so
// `Store<void>` must be reported unless a member makes void meaningful.
const store = (declarations: string, members: string[]) =>
  `${declarations}\nclass Store<T> {\n  n = 1;\n  value!: T;\n  sink!: (value: T, label: string) => void;\n  ${members.join('\n  ')}\n}\ntype A = Store<void>;`;

/** A generator of numbers below n that gives the same sequence for a seed. */
function randomFrom(seed: number) {
  let state = seed;
  return (n: number) => {
    state = (state * 1103515245 + 12345) % 2147483648;
    return Math.floor((state / 2147483648) * n);
  };
}

function shuffled<E>(values: readonly E[], random: (n: number) => number): E[] {
  const result = [...values];
  for (let i = result.length - 1; i > 0; i--) {
    const j = random(i + 1);
    [result[i], result[j]] = [result[j], result[i]];
  }
  return result;
}

// 1. Boundary: n members, or n types in one member, around the limits of 50,
// 1,000 and, with two types for each member, 5,000.
const boundaryHeader = `${ref}
interface Box<X> { x: X }
interface Getter<X> { get(): X }
declare function getter<X>(value: X): Getter<X>;`;
const field = (i: number) => `f${i} = ref({ k${i}: this.n });`;
const method = (i: number) => `f${i}() { return ref({ k${i}: this.n }); }`;
const validField = 'z = ref(() => this.value);';
const boundaryShapes: [string, Program['expect'], (n: number) => string[]][] = [
  ['fields', 'report', n => list(n, field)],
  ['fields, the last one a valid use', 'accept', n => [...list(n - 1, field), validField]],
  ['fields, the first one a valid use', 'accept', n => [validField, ...list(n - 1, field)]],
  ['fields with two types each', 'report', n => list(n, i => `f${i} = ref(ref({ k${i}: this.n }));`)],
  ['fields that use T invalidly', 'report', n => list(n, i => `f${i} = ref({ k${i}: this.sink });`)],
  ['fields that pass T on, invalid', 'report', n => ['box!: Box<T>;', ...list(n, i => `f${i} = ref({ k${i}: this.box });`)]],
  ['fields that pass T on, valid', 'accept', n => list(n, i => `f${i} = ref({ k${i}: getter(this.value) });`)],
  ['fields built on each other', 'report', n => list(n, i => (i ? `f${i} = ref(this.f${i - 1});` : 'f0 = ref(this.n);'))],
  ['types in one field', 'report', n => [`api = { ${list(n, i => `a${i}: ref({ k${i}: this.n })`).join(', ')} };`]],
  ['types in one field, the last one a valid use', 'accept', n => [`api = { ${list(n - 1, i => `a${i}: ref({ k${i}: this.n })`).join(', ')}, z: ref(() => this.value) };`]],
  ['methods', 'report', n => list(n, method)],
  ['methods, the last one a valid use', 'accept', n => [...list(n - 1, method), 'z() { return ref(() => this.value); }']],
  ['members, fields and methods in turn', 'report', n => list(n, i => (i % 2 ? field(i) : method(i)))],
];
const boundary: Program[] = [49, 50, 51, 100, 500, 1000].flatMap(n =>
  boundaryShapes.map(([description, expect, make], k) => {
    const members = make(n), random = randomFrom(5);
    // Fields built on each other depend on their order.
    const orders = members.length > 1 && !description.includes('each other') ? [[...members].reverse(), shuffled(members, random), ...(n > 500 ? [] : [shuffled(members, random)])] : [];
    return { id: `B${n}.${k + 1}`, set: 'boundary', description: `${n} ${description}`, expect, code: store(boundaryHeader, members), reordered: orders.map(o => store(boundaryHeader, o)) };
  }),
);

// 2. Total: finite classes around a total of 5,000 types. Every one must be reported.
const wrappers = (n: number) => list(n, d => `declare function w${d}<W>(value: W): { i${d}: W };`).join('\n');
const manyDeclarations = (d: number) =>
  store(wrappers(d), [`make() { return { ${list(d, a => list(49, i => `a${a}_${i}: w${a}({ k${i}: this.n })`).join(', ')).join(', ')} }; }`]);
const total: [string, string][] = [
  ...[40, 50, 52, 110].map(d => [`49 types from each of ${d} declarations in one method`, manyDeclarations(d)] as [string, string]),
  ...[1000, 1600, 1700, 2500].map(n => [`${n} fields of 3 types`, store(ref, list(n, i => `f${i} = ref(ref({ k${i}: this.n }));`))] as [string, string]),
  ...[2400, 2600].map(n => [`${n} fields of 2 types`, store(ref, list(n, field))] as [string, string]),
  ['1000 fields and 100 methods of 2 types', store(ref, [...list(1000, field), ...list(100, i => `m${i}() { return ref({ m${i}: this.n }); }`)])],
];

// 3. Adversarial: types that expand without end, and finite types whose
// expansion multiplies with the members or the declarations.
const nest = 'declare function nest<X>(value: X): { inner: ReturnType<typeof nest<[X]>> };';
const ring = (n: number) => list(n, i => `declare function n${i}<X>(value: X): { inner: ReturnType<typeof n${(i + 1) % n}<[X]>> };`).join('\n');
const end = (i: number) => `declare function c${i}<X>(value: X): { end: X };`;
const next = (i: number, name: string, key: string) => `${name}: ReturnType<typeof c${i + 1}<{ ${key}: X }>>`;
const step = (i: number, branches: 1 | 2) => `declare function c${i}<X>(value: X): { ${next(i, 'a', 'l')}${branches === 2 ? `; ${next(i, 'b', 'r')}` : ''} };`;
const line = (n: number) => list(n, i => (i === n - 1 ? end(i) : step(i, 1))).join('\n');
const doubling = (n: number) => list(n, i => (i === n - 1 ? end(i) : step(i, 2))).join('\n');
// The first five declarations double the types, so each later one has 32 of
// them: fewer than 50, however many declarations there are.
const fan = (n: number) => list(n, i => (i === n - 1 ? end(i) : step(i, i < 5 ? 2 : 1))).join('\n');
const calls = (n: number, callee: string, use: string) => list(n, i => `f${i} = ${callee}({ k${i}: this.${use} });`);
const callsInMethods = (n: number, callee: string, use: string) => list(n, i => `f${i}() { return ${callee}({ k${i}: this.${use} }); }`);
const adversarial: Program[] = (
  [
    ['1 endless field', 'ends', store(nest, ['f = nest(this.value);'])],
    ['1 endless field without T', 'ends', store(nest, ['f = nest(this.n);'])],
    ['1 endless field after 50 finite ones', 'ends', store(`${ref}\n${nest}`, [...list(50, field), 'e = nest(this.value);'])],
    ['1 endless field and a valid use', 'accept', store(`${ref}\n${nest}`, ['e = nest(this.value);', 'get = ref(() => this.value);'])],
    ['an endless type and a valid use in one field', 'accept', store(nest, ['e = { a: nest(this.value), b: () => this.value };'])],
    ['100 endless fields', 'ends', store(nest, calls(100, 'nest', 'value'))],
    ['1000 endless fields', 'ends', store(nest, calls(1000, 'nest', 'value'))],
    ['100 endless methods', 'ends', store(nest, callsInMethods(100, 'nest', 'value'))],
    ['100 fields on a ring of 40 declarations', 'ends', store(ring(40), calls(100, 'n0', 'value'))],
    ['100 fields on a doubling chain of 40 declarations', 'ends', store(doubling(40), calls(100, 'c0', 'sink'))],
    ['100 fields on a line of 100 declarations', 'report', store(line(100), calls(100, 'c0', 'sink'))],
    ['300 fields on a line of 300 declarations', 'report', store(line(300), calls(300, 'c0', 'sink'))],
    ['20 fields on a fan of 50 declarations', 'report', store(fan(50), calls(20, 'c0', 'sink'))],
    ['10 fields on a fan of 100 declarations', 'report', store(fan(100), calls(10, 'c0', 'sink'))],
    ['25 fields on a fan of 100 declarations', 'report', store(fan(100), calls(25, 'c0', 'sink'))],
    ['50 fields on a fan of 100 declarations', 'report', store(fan(100), calls(50, 'c0', 'sink'))],
    ['100 fields on a fan of 25 declarations', 'report', store(fan(25), calls(100, 'c0', 'sink'))],
    ['100 fields on a fan of 50 declarations', 'report', store(fan(50), calls(100, 'c0', 'sink'))],
    ['100 fields on a fan of 100 declarations', 'report', store(fan(100), calls(100, 'c0', 'sink'))],
    ['100 methods on a fan of 100 declarations', 'report', store(fan(100), callsInMethods(100, 'c0', 'sink'))],
    ['60 fields that hold a recursive interface', 'report', store(`${ref}\ninterface Tree<X> { value: X; kids: Tree<X>[]; parent?: Tree<X> }\ndeclare function tree<X>(value: X): Tree<X>;`, list(60, i => `f${i} = ref({ k${i}: tree(this.value) });`))],
    ['60 fields that hold a recursive interface with a valid use', 'accept', store(`${ref}\ninterface Lazy<X> { get(): X; next: Lazy<X> }\ndeclare function lazy<X>(value: X): Lazy<X>;`, list(60, i => `f${i} = ref({ k${i}: lazy(this.value) });`))],
    ['60 fields that hold this', 'report', store(ref, list(60, i => `f${i} = ref({ k${i}: this });`))],
    ['60 fields that hold a new instance of the class', 'report', store(`${ref}\ndeclare function own<X>(value: X): Store<X>;`, list(60, i => `f${i} = ref({ k${i}: own(this.value) });`))],
    ['a field with a growing type argument, Store<T[]>', 'accept', store(`${ref}\ndeclare function own<X>(value: X): Store<X>;`, ['f = ref({ k: own([this.value]) });'])],
  ] as [string, Program['expect'], string][]
).map(([description, expect, code], i) => ({ id: `A${i + 1}`, set: 'adversarial', description, expect, code, reordered: [] }));

total.push(...[82, 85].map(d => [`1 field on a fan of ${d} declarations`, store(fan(d), calls(1, 'c0', 'sink'))] as [string, string]));

// 4. Shared: every member returns the type of one field, so the number of
// different types does not grow with the members.
const shared: [string, string][] = [[1, 70], [10, 70], [100, 70], [1000, 70], [1, 100], [10, 100], [100, 100]].map(([m, d]) => [
  `${m} member${m > 1 ? 's' : ''} with one type from a fan of ${d} declarations`,
  store(fan(d), ['f = c0({ k: this.sink });', ...list(m - 1, i => `m${i}() { return this.f; }`)]),
]);
const toReport = (set: Program['set'], letter: string, from: [string, string][]): Program[] =>
  from.map(([description, code], i) => ({ id: `${letter}${i + 1}`, set, description, expect: 'report', code, reordered: [] }));

// 5. Ordinary shapes of code, for comparison.
const ordinary: [string, string][] = [
  ['300 classes with annotated members', list(300, i => `class P${i}<T> { value!: T; set(value: T, label: string): void {} n = ${i}; }\ntype Q${i} = P${i}<void>;`).join('\n')],
  ['300 classes with 3 inferred fields and a method each', `${ref}\n${list(300, i => `class P${i}<T> { n = 1; value!: T; a = ref({ x: this.n }); b = ref(this.n); c = [this.n]; size() { return this.n; } }\ntype Q${i} = P${i}<void>;`).join('\n')}`],
  ['50 fields', store(ref, list(50, field))],
  ['50 methods', store(ref, list(50, method))],
];

// 6. Order: the parts of one object, and methods built on each other, in both orders.
const parts = [...list(59, i => `a${i}: ref({ k${i}: this.n })`), 'z: ref(() => this.value)'];
const onEachOther = list(60, i => (i ? `m${i}() { return ref(this.m${i - 1}()); }` : 'm0() { return ref(this.n); }'));
const orders: Program[] = [
  { id: 'Q1', set: 'order', description: '60 types in one field, one of them a valid use', expect: 'accept',
    code: store(ref, [`api = { ${parts.join(', ')} };`]), reordered: [store(ref, [`api = { ${[...parts].reverse().join(', ')} };`])] },
  { id: 'Q2', set: 'order', description: '60 methods built on each other', expect: 'report', code: store(ref, onEachOther), reordered: [store(ref, [...onEachOther].reverse())] },
];

const programs = [...boundary, ...toReport('total', 'T', total), ...adversarial, ...toReport('shared', 'S', shared), ...toReport('ordinary', 'O', ordinary), ...orders];
const [mode, buildArg, out, ...rest] = process.argv.slice(2);
const builds = buildArg.split(',');
const fileName = '/virtual/members/file.ts';
const write = (data: object) => fs.writeFileSync(out, `${JSON.stringify({ environment: environment(), ...data }, null, 1)}\n`);
const typed = (code: string) => {
  const program = createProgram({ [fileName]: code });
  return { parsed: parse(code, fileName, program), program };
};
const limitMs = Number(process.env.VOID_DECISION_LIMIT_MS ?? 600_000);
const timed = new vm.Script('globalThis.decision()');
const decide = (code: string, target: ReturnType<typeof typed>, rule: unknown): string => {
  try {
    (globalThis as any).decision = () => lint(code, fileName, target.parsed, rule).length;
    return timed.runInThisContext({ timeout: limitMs }) ? 'report' : 'accept';
  } catch (error) {
    if ((error as any).code === 'ERR_SCRIPT_EXECUTION_TIMEOUT') {
      return 'not finished';
    }
    if (/Maximum call stack/.test(String(error))) {
      return 'stack overflow';
    }
    throw error;
  }
};
const diagnosticsOf = (target: ReturnType<typeof typed>): number[] | string => {
  try {
    return compilerDiagnostics(target.program, fileName).map(d => d.code);
  } catch (error) {
    if (/Maximum call stack/.test(String(error))) {
      return 'stack overflow';
    }
    throw error;
  }
};

if (mode === 'decide') {
  const rules = builds.map(b => [b, loadRule(b)] as const);
  const [part, parts] = (rest[0] ?? '0/1').split('/').map(Number);
  write({
    limitMs,
    results: programs.filter((_, i) => i % parts === part).map(p => {
      const outcomes = new Map(builds.map(b => [b, new Set<string>()]));
      let compiler: number[] | string = [];
      for (const [i, code] of [p.code, ...p.reordered].entries()) {
        let target = typed(code);
        for (const [b, rule] of rules) {
          const outcome = decide(code, target, rule);
          outcomes.get(b)!.add(outcome);
          if (outcome === 'not finished') {
            target = typed(code); // the checker was interrupted
          }
        }
        if (i === 0) {
          compiler = diagnosticsOf(target);
        }
      }
      const { code, reordered, ...record } = p;
      console.log(`${p.id.padEnd(8)} expected ${p.expect}: ${builds.map(b => `${b} ${[...outcomes.get(b)!].join('/')}`).join(', ')}  ${p.description}`);
      return { ...record, characters: code.length, orders: 1 + reordered.length, compiler, outcomes: Object.fromEntries([...outcomes].map(([b, o]) => [b, [...o]])) };
    }),
  });
} else if (mode === 'random') {
  const [seed, count] = rest.map(Number);
  const random = randomFrom(seed);
  const pick = <E,>(values: readonly E[]) => values[random(values.length)];
  const header = `${ref}
declare function pair<X, Y>(x: X, y: Y): { x: X; y: Y };
declare function later<X>(value: X): (label: string) => { got: X };
interface Signal<X> { current: X }
declare function signal<X>(value: X): Signal<X>;
interface Source<X> { get(): X }
declare function source<X>(value: X): Source<X>;`;
  let key = 0;
  const leaf = (valid: boolean) =>
    pick(['this.n', `{ k${key++}: this.n }`, `{ k${key++}: this.sink }`, `'s${key++}'`, 'this.value', `{ k${key++}: this.value }`, ...(valid && random(4) === 0 ? ['() => this.value', 'source(this.value)'] : [])]);
  const expression = (depth: number, valid: boolean): string => {
    if (depth <= 0) {
      return leaf(valid);
    }
    const inner = expression(depth - 1, valid);
    switch (random(6)) {
      case 0: return `ref(${inner})`;
      case 1: return `ref({ k${key++}: ${inner} })`;
      case 2: return `pair(${inner}, ${expression(depth - 2, valid)})`;
      case 3: return `signal(${inner})`;
      case 4: return valid ? `later(${inner})` : `ref(${inner})`;
      default: return `{ a: ${inner}, b: ${expression(depth - 2, valid)} }`;
    }
  };
  const reference = loadRule('fc90becff-limit-5000');
  const rules = builds.map(b => [b, loadRule(b)] as const);
  const missed = Object.fromEntries(builds.map(b => [b, 0])), falseReports = Object.fromEntries(builds.map(b => [b, 0]));
  let reported = 0, accepted = 0, notCompiled = 0;
  for (let c = 0; c < count; c++) {
    const valid = random(3) === 0, size = pick([5, 20, 49, 50, 51, 60, 80, 120]), kind = random(3);
    const members = list(size, i => {
      const value = `ref(${expression(random(3), valid && random(6) === 0)})`;
      return kind === 2 || (kind === 1 && random(2)) ? `m${i}() { return ${value}; }` : `f${i} = ${value};`;
    });
    const code = store(header, members), target = typed(code);
    if (diagnosticsOf(target).length) {
      notCompiled++;
      continue;
    }
    const expect = decide(code, target, reference);
    expect === 'report' ? reported++ : accepted++;
    for (const [b, rule] of rules) {
      const got = decide(code, target, rule);
      if (got !== expect) {
        (got === 'accept' ? missed : falseReports)[b]++;
      }
    }
  }
  write({ seed, classes: count, notCompiled, toReport: reported, toAccept: accepted, missed, falseReports });
  console.log(JSON.stringify({ seed, toReport: reported, toAccept: accepted, notCompiled, missed, falseReports }));
} else if (mode === 'one') {
  // <build> <id>: one measured lint, printed as JSON.
  const { code } = programs.find(p => p.id === out)!;
  const warmUp = 'type Q = Set<void>;';
  const rule = buildArg === 'none' ? null : loadRule(buildArg);
  for (let i = 0; rule && i < 5; i++) {
    lint(warmUp, fileName, typed(warmUp).parsed, rule);
  }
  const { parsed, program } = typed(code) as any;
  program.getTypeChecker();
  globalThis.gc!();
  const types = program.getTypeCount(), instantiations = program.getInstantiationCount();
  const before = process.memoryUsage().heapUsed, profiler = new v8.GCProfiler();
  profiler.start();
  const cpu = process.cpuUsage(), start = performance.now();
  const reports = rule ? lint(code, fileName, parsed, rule).length : null;
  const elapsedMs = performance.now() - start, used = process.cpuUsage(cpu);
  const atEnd = process.memoryUsage().heapUsed;
  const peak = Math.max(atEnd, ...profiler.stop()!.statistics.map((s: any) => s.beforeGC.heapStatistics.usedHeapSize));
  globalThis.gc!();
  console.log(JSON.stringify({
    reports, types: program.getTypeCount() - types, instantiations: program.getInstantiationCount() - instantiations,
    cpuMs: (used.user + used.system) / 1000, elapsedMs,
    peakHeapGrowthMb: (peak - before) / 1e6, keptHeapMb: (process.memoryUsage().heapUsed - before) / 1e6, peakResidentMb: process.resourceUsage().maxRSS / 1024,
  }));
} else if (mode === 'cost' || mode === 'memory') {
  const rounds = Number(rest[0]);
  const chosen = programs.filter(p => (rest[1] ? rest[1].split(',').includes(p.id) : p.set === 'ordinary'));
  const measured = ['none', ...builds];
  const flags = mode === 'memory' ? ['--max-semi-space-size=512', '--max-old-space-size=6000'] : [];
  const results = chosen.map(({ id, set, description, expect }) => ({ id, set, description, expect, runs: [] as object[] }));
  for (let round = 0; round < rounds; round++) {
    for (const r of results) {
      for (let k = 0; k < measured.length; k++) {
        const build = measured[(k + round) % measured.length];
        const node = [process.execPath, '--no-warnings', '--expose-gc', ...flags, '--experimental-strip-types', import.meta.filename, 'one', build, r.id];
        const command = process.platform === 'darwin' ? ['/usr/bin/time', '-l', ...node] : node;
        const child = spawnSync(command[0], command.slice(1), { encoding: 'utf8' });
        if (child.status !== 0) {
          throw new Error(`${build} ${r.id}: ${child.stderr}`);
        }
        const instructions = /(\d+)\s+instructions retired/.exec(child.stderr);
        r.runs.push({ round, build, ...JSON.parse(child.stdout), instructions: instructions ? Number(instructions[1]) : null, load: Number(os.loadavg()[0].toFixed(1)) });
      }
    }
    console.log(`round ${round + 1} of ${rounds} done, load ${os.loadavg()[0].toFixed(1)}`);
  }
  write({ nodeFlags: flags, machine: { cpu: os.cpus()[0].model, memoryGb: Math.round(os.totalmem() / 2 ** 30), startedAt: new Date(Date.now() - performance.now()).toISOString(), finishedAt: new Date().toISOString() }, results });
} else {
  throw new Error(`unknown mode ${mode}; see the usage at the top of this file`);
}
