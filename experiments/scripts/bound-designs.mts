// The three designs of the correction for review finding RV5, compared on the
// same programs (report Section 14.4): a cap on the nesting depth (83ae94a0b),
// a limit on the number of types with a recursive search (502bc0524), and the
// same limit with a queue (bd0fe74d3); v2.0.0 has no bound. All three were
// commits of the pull request's branch; only the last one is its head.
//
// The type parameter of the finite programs is only used in a parameter that
// callers cannot leave out, so a report is expected. The endless ones must end.
//
// Usage: node --experimental-strip-types bound-designs.mts <out.json>
import * as fs from 'node:fs';

import { compilerDiagnostics, createProgram, environment, lintSnippet, loadRule } from './lib/harness.mts';

const helpers = `declare function sink<U, K>(value: U, key: K): { set: (value: U, key: K) => void };
declare function wrap<U>(inner: U): { inner: U };
`;
const call = "\nexport const made = make<void>(undefined, 'a');\n";
const finite = (body: string) => `${helpers}function make<T>(value: T, label: string) {\n  const one = wrap(sink(value, 0));\n  return ${body};\n}${call}`;
const ring = (k: number) =>
  `${Array.from({ length: k }, (_, i) => `declare function f${i}<X>(value: X): { [K in 'inner']: ReturnType<typeof f${(i + 1) % k}<[X]>> };`).join('\n')}\nfunction make<T>(value: T, label: string) {\n  return f0(value);\n}${call}`;
const arrays = (levels: number) =>
  `declare function f<X>(value: X): { [K in 'inner']: ReturnType<typeof f<[X]>>${'[]'.repeat(levels)} };\nfunction make<T>(value: T, label: string) {\n  return f(value);\n}${call}`;

const programs: { id: string; description: string; expect: 'ends' | 'report'; code: string }[] = [
  { id: 'O1', description: 'one last: { p: wrap(wrap(one)), q: one }', expect: 'report', code: finite('{ p: wrap(wrap(one)), q: one }') },
  { id: 'O2', description: 'one first: { q: one, p: wrap(wrap(one)) }', expect: 'report', code: finite('{ q: one, p: wrap(wrap(one)) }') },
  { id: 'N2', description: 'two types nested', expect: 'report', code: finite('wrap(one)') },
  { id: 'N3', description: 'three types nested', expect: 'report', code: finite('wrap(wrap(one))') },
  { id: 'N50', description: '50 types nested', expect: 'report', code: finite(`${'wrap('.repeat(49)}one${')'.repeat(49)}`) },
  ...[1, 2, 10, 20, 40, 80, 160].map(k => ({ id: `E${k}`, description: `endless, ${k} declaration${k > 1 ? 's' : ''} in a ring`, expect: 'ends' as const, code: ring(k) })),
  ...[10, 40].map(k => ({ id: `A${k}`, description: `endless, through ${k} levels of arrays`, expect: 'ends' as const, code: arrays(k) })),
];
const builds = ['v2.0.0', '83ae94a0b', '502bc0524', 'bd0fe74d3'];
const rules = Object.fromEntries(builds.map(b => [b, loadRule(b)]));
const fileName = '/virtual/bound/file.ts';
const results = programs.map(p => {
  const diagnostics = compilerDiagnostics(createProgram({ [fileName]: p.code }), fileName);
  const outcomes = Object.fromEntries(
    builds.map(b => {
      try {
        return [b, lintSnippet(p.code, rules[b], undefined, true, fileName).length ? 'report' : 'accept'];
      } catch (error) {
        return [b, /call stack/.test(String(error)) ? 'stack overflow' : `error: ${String(error).split('\n')[0]}`];
      }
    }),
  );
  console.log(`${p.id.padEnd(4)} tsc [${diagnostics.map(d => d.code).join(' ')}] expected ${p.expect}: ${builds.map(b => `${b} ${outcomes[b]}`).join(', ')}  ${p.description}`);
  return { ...p, diagnostics, outcomes };
});
fs.writeFileSync(process.argv[2], `${JSON.stringify({ environment: environment(), results }, null, 1)}\n`);
