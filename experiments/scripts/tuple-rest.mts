// Investigates whether no-invalid-void-type treats a rest parameter whose
// type is a tuple with required elements, such as `...args: [label: string]`,
// as optional, and whether TypeScript lets callers leave out the parameter
// before it when that parameter's type is `void`.
//
// Part 1 asks the TypeScript compiler: for each signature shape, which calls
// type-check when T is `void` and when T is `undefined`. `void` makes the
// first parameter omittable exactly when `h()` checks with `void` but not
// with `undefined`.
// Part 2 lints `H<void>` with every rule variant, with type information.
//
// Usage: node --experimental-strip-types tuple-rest.mts <out.json> <variant,...>
import * as fs from 'node:fs';

import { compilerDiagnostics, createProgram, environment, loadRule, lintSnippet } from './lib/harness.mts';

interface Shape {
  id: string;
  declaration: string;
  /** The `void` instantiation that is linted. */
  use: string;
  /** Calls whose type-checking is compared, with `$` standing for the instance. */
  calls: string[];
  note?: string;
}

const calls = ['$()', '$(undefined)', "$('label')", "$(undefined, 'label')"];

const shapes: Shape[] = [
  { id: 'S1', declaration: 'type H<T> = (value: T) => void;', use: 'H<void>', calls, note: 'control: last required parameter' },
  { id: 'S2', declaration: 'type H<T> = (value: T, ...args: [label: string]) => void;', use: 'H<void>', calls, note: 'the case under investigation' },
  { id: 'S3', declaration: 'type H<T> = (value: T, label: string) => void;', use: 'H<void>', calls, note: 'control: the same arity without a rest parameter' },
  { id: 'S4', declaration: 'type H<T> = (value: T, ...args: [label?: string]) => void;', use: 'H<void>', calls },
  { id: 'S5', declaration: 'type H<T> = (value: T, ...args: string[]) => void;', use: 'H<void>', calls },
  { id: 'S6', declaration: 'type H<T> = (value: T, ...args: []) => void;', use: 'H<void>', calls },
  { id: 'S7', declaration: 'type H<T> = (value: T, ...args: [string, ...number[]]) => void;', use: 'H<void>', calls },
  { id: 'S8', declaration: 'type H<T> = (value: T, ...args: readonly [label: string]) => void;', use: 'H<void>', calls },
  { id: 'S9', declaration: 'type H<T> = (value: T, ...args: [label: string] | []) => void;', use: 'H<void>', calls, note: 'union of tuples' },
  { id: 'S10', declaration: 'type Args = [label: string];\ntype H<T> = (value: T, ...args: Args) => void;', use: 'H<void>', calls, note: 'tuple through an alias' },
  { id: 'S11', declaration: 'type H<T> = (...args: [value: T]) => void;', use: 'H<void>', calls, note: 'T as a rest tuple element' },
  { id: 'S12', declaration: 'type H<T> = (...args: [value: T, label: string]) => void;', use: 'H<void>', calls, note: 'T as a non-final rest tuple element' },
  { id: 'S13', declaration: 'type H<T, A extends unknown[] = [label: string]> = (value: T, ...args: A) => void;', use: 'H<void>', calls, note: 'generic rest parameter' },
  { id: 'S14', declaration: 'interface I<T> {\n  m(value: T, ...args: [label: string]): void;\n}\ntype H<T> = I<T>["m"];', use: 'I<void>', calls, note: 'method signature' },
  { id: 'S15', declaration: 'declare function make<T>(): (value: T, ...args: [label: string]) => void;\ntype H<T> = (value: T, ...args: [label: string]) => void;', use: 'make<void>()', calls, note: 'call expression, declared return type' },
  { id: 'S17', declaration: 'type H<T> = (value: T, ...args: [label: string] | [count: number]) => void;', use: 'H<void>', calls, note: 'union of tuples that all require an argument' },
  { id: 'S18', declaration: 'declare function f<T>(value: T, ...args: [label: string]): void;\ntype H<T> = typeof f<T>;', use: 'f<void>()', calls, note: 'call expression of a declared function' },
  { id: 'S16', declaration: 'function make<T>() {\n  return (value: T, ...args: [label: string]) => {};\n}\ntype H<T> = ReturnType<typeof make<T>>;', use: 'make<void>()', calls, note: 'call expression, inferred return type' },
];

const [out, variantList] = process.argv.slice(2);
const variants = variantList.split(',');
const rules = Object.fromEntries(variants.map(v => [v, loadRule(v)]));

function checkCalls(shape: Shape, typeArgument: string) {
  // Declarations may span lines, so lines are split before calls are added.
  const lines = [shape.declaration, `declare const h: H<${typeArgument}>;`].join('\n').split('\n');
  const callLines = shape.calls.map(call => {
    lines.push(`${call.replace('$', 'h')};`);
    return lines.length;
  });
  const fileName = '/virtual/calls.ts';
  const program = createProgram({ [fileName]: lines.join('\n') });
  const diagnostics = compilerDiagnostics(program, fileName);
  const declarationErrors = diagnostics.filter(d => !callLines.includes(d.line));
  if (declarationErrors.length) {
    throw new Error(`${shape.id} <${typeArgument}>: ${JSON.stringify(declarationErrors)}`);
  }
  return Object.fromEntries(
    shape.calls.map((call, index) => {
      const errors = diagnostics.filter(d => d.line === callLines[index]);
      return [call, errors.length ? errors.map(d => `TS${d.code}`).join(',') : 'ok'];
    }),
  );
}

const results = shapes.map(shape => {
  const withVoid = checkCalls(shape, 'void');
  const withUndefined = checkCalls(shape, 'undefined');
  const omittable = withVoid['$()'] === 'ok' && withUndefined['$()'] !== 'ok';
  const code = `${shape.declaration}\ntype Use = ${shape.use.endsWith(')') ? `ReturnType<typeof ${shape.use.slice(0, -2)}>` : shape.use};\n${shape.use.endsWith(')') ? `${shape.use};\n` : ''}`;
  const reports = Object.fromEntries(
    Object.entries(rules).map(([variant, rule]) => [
      variant,
      lintSnippet(code, rule, undefined, true).map(r => `${r.line}:${r.column} ${r.messageId}`),
    ]),
  );
  return { ...shape, code, compiler: { undefined: withUndefined, void: withVoid }, voidMakesValueOmittable: omittable, reports };
});

for (const r of results) {
  console.log(`${r.id.padEnd(4)} omittable=${String(r.voidMakesValueOmittable).padEnd(5)} void:${JSON.stringify(r.compiler.void)}`);
  for (const [variant, reports] of Object.entries(r.reports)) {
    console.log(`       ${variant.padEnd(16)} ${reports.join(', ') || '(none)'}`);
  }
}
fs.writeFileSync(out, JSON.stringify({ environment: environment(), results }, null, 2) + '\n');
