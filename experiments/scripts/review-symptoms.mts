// Reproduces the symptoms reported in the review of PR #13433 (report
// Section 11.7) on the built variants, without changing them. Every case runs
// in a child process of its own with a timeout, so that a stack overflow or a
// hang is recorded instead of ending the experiment. Root causes and fixes are
// not part of this report.
//
// The timeout is 60 s; VOID_TIMEOUT_MS sets another one for a machine under load,
// where a slow start would otherwise be recorded as a timeout.
//
// Usage: node --experimental-strip-types review-symptoms.mts <variant,...> <out.json>
//        (child) node --experimental-strip-types review-symptoms.mts --case <id> <variant>
import { spawnSync } from 'node:child_process';
import * as fs from 'node:fs';
import { fileURLToPath } from 'node:url';

import { compilerDiagnostics, createProgram, linter, loadRule, parse, ts } from './lib/harness.mts';

interface Case {
  /** Review thread (1-4) and reported defect (R1-R5). */
  thread: number;
  defect: string;
  id: string;
  description: string;
  rule: 'no-invalid-void-type' | 'no-unnecessary-type-arguments';
  files: Record<string, string>;
  /** What the reviewer's comment implies is correct; for controls, the existing behavior. */
  expect: 'report' | 'no report' | 'report with fix' | 'terminates';
  /** For R1: the type alias whose meaning a fix would change. */
  alias?: string;
}

const V = '/virtual/review';
const cases: Case[] = [
  {
    thread: 1, defect: 'R1', id: 'R1a', rule: 'no-unnecessary-type-arguments', expect: 'no report', alias: 'Made',
    description: 'typeof import() instantiation expression',
    files: {
      [`${V}/mod.ts`]: 'export function make<T = string>(value: T): T {\n  return value;\n}\n',
      [`${V}/file.ts`]: "export type Made = typeof import('./mod').make<string>;\n",
    },
  },
  {
    thread: 1, defect: 'R1', id: 'R1b', rule: 'no-unnecessary-type-arguments', expect: 'no report', alias: 'Made',
    description: 'typeof import() with a qualified name',
    files: {
      [`${V}/mod.ts`]: 'export namespace ns {\n  export function make<T = string>(value: T): T {\n    return value;\n  }\n}\n',
      [`${V}/file.ts`]: "export type Made = typeof import('./mod').ns.make<string>;\n",
    },
  },
  {
    thread: 1, defect: 'R1', id: 'R1c', rule: 'no-unnecessary-type-arguments', expect: 'report with fix', alias: 'Made',
    description: 'control: import() type reference with a default type argument',
    files: {
      [`${V}/mod.ts`]: 'export interface Box<T = string> {\n  value: T;\n}\n',
      [`${V}/file.ts`]: "export type Made = import('./mod').Box<string>;\n",
    },
  },
  {
    thread: 1, defect: 'R1', id: 'R1d', rule: 'no-unnecessary-type-arguments', expect: 'no report', alias: 'Made',
    description: 'control: typeof instantiation expression of an imported function',
    files: {
      [`${V}/mod.ts`]: 'export function make<T = string>(value: T): T {\n  return value;\n}\n',
      [`${V}/file.ts`]: "import { make } from './mod';\nexport type Made = typeof make<string>;\n",
    },
  },
  {
    thread: 2, defect: 'R2', id: 'R2a', rule: 'no-invalid-void-type', expect: 'report',
    description: 'new with an explicit constructor (T in a non-last parameter)',
    files: {
      [`${V}/file.ts`]: "class Box<T> {\n  constructor(public value: T, label: string) {}\n}\nexport const box = new Box<void>(undefined, 'a');\n",
    },
  },
  {
    thread: 2, defect: 'R2', id: 'R2b', rule: 'no-invalid-void-type', expect: 'report',
    description: 'control: new with the implicit constructor',
    files: { [`${V}/file.ts`]: 'class Box<T> {\n  value!: T;\n}\nexport const box = new Box<void>();\n' },
  },
  {
    thread: 3, defect: 'R3', id: 'R3a', rule: 'no-invalid-void-type', expect: 'no report',
    description: 'arrow-function field returning T',
    files: { [`${V}/file.ts`]: 'export class Store<T> {\n  constructor(private value: T, label: string) {}\n  get = (): T => this.value;\n}\nexport type S = Store<void>;\n' },
  },
  {
    thread: 3, defect: 'R3', id: 'R3b', rule: 'no-invalid-void-type', expect: 'no report',
    description: 'control: method returning T',
    files: { [`${V}/file.ts`]: 'export class Store<T> {\n  constructor(private value: T, label: string) {}\n  get(): T {\n    return this.value;\n  }\n}\nexport type S = Store<void>;\n' },
  },
  {
    thread: 3, defect: 'R3', id: 'R3c', rule: 'no-invalid-void-type', expect: 'no report',
    description: 'arrow-function field with T as its only parameter',
    files: { [`${V}/file.ts`]: 'export class Emitter<T> {\n  emit = (payload: T): void => {};\n}\nexport type E = Emitter<void>;\n' },
  },
  {
    thread: 3, defect: 'R3', id: 'R3d', rule: 'no-invalid-void-type', expect: 'no report',
    description: 'control: method with T as its only parameter',
    files: { [`${V}/file.ts`]: 'export class Emitter<T> {\n  emit(payload: T): void {}\n}\nexport type E = Emitter<void>;\n' },
  },
  {
    thread: 3, defect: 'R3', id: 'R3e', rule: 'no-invalid-void-type', expect: 'report',
    description: 'control: data field initialized without a function',
    files: { [`${V}/file.ts`]: 'export class Holder<T> {\n  value = undefined as unknown as T;\n}\nexport type H = Holder<void>;\n' },
  },
  {
    thread: 4, defect: 'R4', id: 'R4a', rule: 'no-invalid-void-type', expect: 'no report',
    description: 'inferred return type: T | null first in a non-last parameter, then returned',
    files: { [`${V}/file.ts`]: 'export class Pair<T> {\n  private v: T | null = null;\n  make() {\n    return { set: (x: T | null, label: string) => {}, read: () => this.v };\n  }\n}\nexport type P = Pair<void>;\n' },
  },
  {
    thread: 4, defect: 'R4', id: 'R4b', rule: 'no-invalid-void-type', expect: 'no report',
    description: 'control: the same members in the reverse order',
    files: { [`${V}/file.ts`]: 'export class Pair<T> {\n  private v: T | null = null;\n  make() {\n    return { read: () => this.v, set: (x: T | null, label: string) => {} };\n  }\n}\nexport type P = Pair<void>;\n' },
  },
  {
    // T never reaches a property at a finite depth, so the reference semantics
    // gives no answer; the reviewer's claim concerns termination only.
    thread: 4, defect: 'R5', id: 'R5a', rule: 'no-invalid-void-type', expect: 'terminates',
    description: 'inferred return type: recursive inline mapped type',
    files: { [`${V}/file.ts`]: "type Outer<T> = { a: { [K in 'x']: Outer<{ [P in K]: T }>['a'] } };\nexport class C<T> {\n  m() {\n    return null! as Outer<T>['a'];\n  }\n}\nexport type X = C<void>;\n" },
  },
  {
    thread: 4, defect: 'R5', id: 'R5b', rule: 'no-invalid-void-type', expect: 'no report',
    description: 'control: finite inline nesting, 60 levels, T in the innermost property',
    files: { [`${V}/file.ts`]: `export class C<T> {\n  m() {\n    return null! as ${'{ a: '.repeat(60)}T${' }'.repeat(60)};\n  }\n}\nexport type X = C<void>;\n` },
  },
];

function runCase(id: string, variant: string) {
  const c = cases.find(x => x.id === id)!;
  const fileName = `${V}/file.ts`;
  const program = createProgram(c.files);
  if (variant === 'tsc') {
    // The compiler alone: full type check of the file, no rule.
    return { compilerDiagnostics: compilerDiagnostics(program, fileName).map(d => `TS${d.code} line ${d.line}`), reports: [] };
  }
  const code = c.files[fileName];
  const rule = loadRule(variant, c.rule);
  const config = [{
    files: ['**/*.ts'],
    languageOptions: { parser: { parseForESLint: () => parse(code, fileName, program) } },
    plugins: { experiment: { rules: { rule } } },
    rules: { 'experiment/rule': 'error' },
  }];
  const messages = linter.verify(code, config as never, fileName);
  const fatal = messages.find(m => m.fatal || m.ruleId == null);
  const reports = messages.filter(m => m.ruleId === 'experiment/rule');
  let fixed: string | undefined;
  const fix = reports.find(m => m.fix)?.fix;
  if (fix) {
    fixed = code.slice(0, fix.range[0]) + fix.text + code.slice(fix.range[1]);
  }
  // For R1: what the alias means before and after the fix, by the checker.
  const meaning = (source: string) => {
    const p = createProgram({ ...c.files, [fileName]: source });
    const checker = p.getTypeChecker();
    const sf = p.getSourceFile(fileName)!;
    const alias = sf.statements.find(s => ts.isTypeAliasDeclaration(s) && s.name.text === c.alias) as import('typescript').TypeAliasDeclaration | undefined;
    return alias ? checker.typeToString(checker.getTypeAtLocation(alias.name), undefined, ts.TypeFormatFlags.NoTruncation) : undefined;
  };
  return {
    compilerDiagnostics: compilerDiagnostics(program, fileName).map(d => `TS${d.code} line ${d.line}`),
    fatal: fatal?.message,
    fixed,
    meaningAfterFix: c.alias && fixed ? meaning(fixed) : undefined,
    meaningBefore: c.alias ? meaning(code) : undefined,
    reports: reports.map(m => ({ line: m.line, messageId: m.messageId })),
  };
}

const self = fileURLToPath(import.meta.url);
if (process.argv[2] === '--case') {
  console.log(JSON.stringify(runCase(process.argv[3], process.argv[4])));
} else {
  const [variantArg, out] = process.argv.slice(2);
  const results = [];
  for (const c of cases) {
    for (const variant of variantArg.split(',')) {
      const started = process.hrtime.bigint();
      const child = spawnSync(process.execPath, ['--no-warnings', '--stack-trace-limit=100000', '--experimental-strip-types', self, '--case', c.id, variant], {
        encoding: 'utf8', env: process.env, timeout: Number(process.env.VOID_TIMEOUT_MS ?? 60_000),
      });
      const seconds = Number(process.hrtime.bigint() - started) / 1e9;
      let result: any;
      let outcome: string;
      if (child.status === 0) {
        result = JSON.parse(child.stdout.trim().split('\n').at(-1)!);
        const reported = result.reports.length > 0;
        outcome = variant === 'tsc' ? 'checked' : result.fatal ? 'fatal' : reported ? (result.fixed ? 'report with fix' : 'report') : 'no report';
      } else {
        const stderr = child.stderr ?? '';
        outcome = child.error?.message.includes('ETIMEDOUT') ? 'timeout'
          : /Maximum call stack size exceeded/.test(stderr) ? 'stack overflow' : `exit ${child.status ?? child.signal}`;
        // Which code the frames on the stack at the overflow belong to.
        const frames = stderr.split('\n').filter(l => /^\s+at /.test(l));
        const owner = (l: string) => /no-invalid-void-type-utils\/getTypeParameterUses\.js/.test(l) ? 'getTypeParameterUses'
          : /typescript\.js/.test(l) ? 'typescript' : /no-invalid-void-type/.test(l) ? 'rule (other files)' : 'other';
        const frameOwners: Record<string, number> = {};
        for (const l of frames) {
          frameOwners[owner(l)] = (frameOwners[owner(l)] ?? 0) + 1;
        }
        // Machine paths are reduced to the file name (and line:column).
        const strip = (l: string) => l.trim().replace(/\(?\/[^ ]*\/([^/ ]+:\d+:\d+)\)?/, '($1)')
          .replace(/\/(?:Users|private|home|var|tmp)\/[^\s:()]*\/([^/\s:()]+)/g, '$1');
        result = { frameOwners, frames: frames.length, stderrHead: stderr.split('\n').filter(l => l.trim()).slice(0, 8).map(strip),
                   bottomFrames: frames.slice(-12).map(strip) };
      }
      const agrees = c.expect === 'terminates' && variant !== 'tsc' ? ['report', 'no report'].includes(outcome)
        : variant === 'tsc' ? outcome === 'checked' : outcome === c.expect;
      results.push({ ...c, files: undefined, code: c.files[`${V}/file.ts`], variant, outcome, agrees, seconds: Math.round(seconds * 100) / 100, ...result });
      console.log(`${c.id.padEnd(4)} ${variant.padEnd(16)} ${outcome.padEnd(16)} expected ${c.expect.padEnd(16)} ${agrees ? 'agrees' : 'DIFFERS'}  ${c.description}`);
    }
  }
  fs.writeFileSync(out, JSON.stringify({ node: process.version, typescript: ts.version, results }, null, 1) + '\n');
}
