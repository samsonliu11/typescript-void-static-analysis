// Probes of the corrections made after the review of PR #13433 (report
// Section 14.8): variations of the corrected patterns and the limits that remain
// at bd0fe74d3. They were written after reading the corrections and are not
// part of the 97 cases of the correctness suite, so that its results stay
// comparable. `expect` follows the reference semantics R of Section 5.2.
//
// Usage: node --experimental-strip-types post-review-probes.mts <variant,...> <out.json>
import * as fs from 'node:fs';

import { compilerDiagnostics, createProgram, environment, lintSnippet, loadRule } from './lib/harness.mts';

interface Probe {
  id: string;
  /** correction: a pattern that a correction covers; limit: one that it does not. */
  kind: 'correction' | 'limit';
  finding: string;
  expect: 'accept' | 'report';
  description: string;
  code: string;
}

/** A call whose inferred return type has `n` types from one declaration, with T only in a parameter that callers cannot leave out. */
const instantiations = (n: number) =>
  `declare function box<U, K>(value: U, key: K): { set: (value: U, key: K) => void };
function make<T>(value: T, label: string) {
  return {
${Array.from({ length: n }, (_, i) => `    p${i}: box(value, ${i} as const),`).join('\n')}
  };
}
export const made = make<void>(undefined, 'a');
`;

const probes: Probe[] = [
  {
    id: 'P1', kind: 'correction', finding: 'RV2', expect: 'report', description: 'new of a class that inherits its constructor',
    code: "class Base<T> {\n  constructor(public value: T, label: string) {}\n}\nclass Derived<U> extends Base<U> {}\nexport const d = new Derived<void>(undefined, 'a');\n",
  },
  {
    id: 'P2', kind: 'correction', finding: 'RV2', expect: 'accept', description: 'new of a class with a constructor and a method returning T',
    code: "class Box<T> {\n  constructor(private value: T, label: string) {}\n  get(): T {\n    return this.value;\n  }\n}\nexport const b = new Box<void>(undefined, 'a');\n",
  },
  {
    id: 'P3', kind: 'limit', finding: 'RV2', expect: 'report', description: 'new of a class expression held by a variable',
    code: "const Box = class<T> {\n  constructor(public value: T, label: string) {}\n};\nexport const b = new Box<void>(undefined, 'a');\n",
  },
  {
    id: 'P4', kind: 'correction', finding: 'RV3', expect: 'accept', description: 'field initialized with a function expression',
    code: 'class Getter<T> {\n  value!: T;\n  get = function (this: Getter<T>): T {\n    return this.value;\n  };\n}\nexport type G = Getter<void>;\n',
  },
  {
    id: 'P5', kind: 'correction', finding: 'RV3', expect: 'accept', description: 'field initialized with an arrow function, inferred return type',
    code: 'class Getter<T> {\n  value!: T;\n  get = () => this.value;\n}\nexport type G = Getter<void>;\n',
  },
  {
    id: 'P6', kind: 'limit', finding: 'RV3', expect: 'accept', description: 'field initialized with an arrow function in parentheses',
    code: 'class Getter<T> {\n  value!: T;\n  get = ((): T => this.value);\n}\nexport type G = Getter<void>;\n',
  },
  {
    id: 'P7', kind: 'limit', finding: 'RV3', expect: 'accept', description: 'field initialized with an arrow function passed through a call',
    code: 'declare function memo<F>(f: F): F;\nclass Getter<T> {\n  value!: T;\n  get = memo((): T => this.value);\n}\nexport type G = Getter<void>;\n',
  },
  {
    id: 'P8', kind: 'limit', finding: 'RV3', expect: 'accept', description: 'field initialized with an object holding an arrow function',
    code: 'class Getter<T> {\n  value!: T;\n  api = { get: (): T => this.value };\n}\nexport type G = Getter<void>;\n',
  },
  {
    id: 'P9', kind: 'limit', finding: 'RV3', expect: 'accept', description: 'field initialized with an arrow function and a type assertion',
    code: 'class Getter<T> {\n  value!: T;\n  get = (() => this.value) as () => T;\n}\nexport type G = Getter<void>;\n',
  },
  {
    id: 'P10', kind: 'correction', finding: 'RV4', expect: 'accept', description: 'same type first as an element, then as a return type',
    code: "function make<T>(value: T, label: string) {\n  const v = value as T | null;\n  return { set(x: T | null, l: string) {}, get: () => v };\n}\nexport const m = make<void>(undefined, 'a');\n",
  },
  {
    id: 'P11', kind: 'correction', finding: 'RV5', expect: 'report', description: '50 inferred types from one declaration, T only in a required parameter', code: instantiations(50),
  },
  {
    id: 'P12', kind: 'limit', finding: 'RV5', expect: 'report', description: '51 inferred types from one declaration, T only in a required parameter', code: instantiations(51),
  },
];

const [variantArg, out] = process.argv.slice(2);
const variants = variantArg.split(',');
const rules = Object.fromEntries(variants.map(v => [v, loadRule(v)]));
const fileName = '/virtual/probes/file.ts';
const results = probes.map(probe => {
  const program = createProgram({ [fileName]: probe.code });
  const diagnostics = compilerDiagnostics(program, fileName);
  const outcomes = Object.fromEntries(
    variants.map(v => {
      try {
        return [v, lintSnippet(probe.code, rules[v], undefined, true, fileName).length ? 'report' : 'accept'];
      } catch (error) {
        return [v, `error: ${(error as Error).message.split('\n')[0]}`];
      }
    }),
  );
  console.log(
    `${probe.id.padEnd(4)} ${probe.kind.padEnd(10)} ${probe.finding} expected ${probe.expect.padEnd(6)} ` +
      variants.map(v => `${v} ${outcomes[v]}${outcomes[v] === probe.expect ? '' : ' (wrong)'}`).join(', ') +
      `  tsc [${diagnostics.map(d => `TS${d.code}`).join(' ')}]  ${probe.description}`,
  );
  return { ...probe, diagnostics, outcomes };
});
fs.writeFileSync(out, `${JSON.stringify({ environment: environment(), results }, null, 2)}\n`);
