// Runs the correctness cases (experiments/regression/correctness-cases.mts)
// against every rule variant, with and without type information, and the
// TypeScript probes with `void` and with `undefined`.
//
// Usage: node --experimental-strip-types correctness.mts <out-dir> <variant,...>
// Writes <out-dir>/cases.json (raw) and <out-dir>/cases.csv (one row per case
// and variant).
import * as fs from 'node:fs';
import * as path from 'node:path';

import { cases } from '../regression/correctness-cases.mts';
import { compilerDiagnostics, compilerOptions, createProgram, environment, lint, loadRule, parse } from './lib/harness.mts';

const [outDir, variantList] = process.argv.slice(2);
const variants = variantList.split(',');
const rules = Object.fromEntries(variants.map(v => [v, loadRule(v)]));

function optionsFor(fileNames: string[]) {
  return fileNames.some(f => f.endsWith('.js')) ? { ...compilerOptions, allowJs: true, checkJs: true } : compilerOptions;
}

function probe(code: string, typeArgument: string) {
  const fileName = '/virtual/probe/probe.ts';
  const program = createProgram({ [fileName]: code.replaceAll('$T', typeArgument) });
  const diagnostics = compilerDiagnostics(program, fileName);
  return diagnostics.length ? diagnostics.map(d => `TS${d.code}`).join(',') : 'ok';
}

const results = cases.map(c => {
  const dir = `/virtual/${c.id}`;
  const fileName = path.join(dir, c.fileName ?? 'file.ts');
  const inMemory = { [fileName]: c.code, ...Object.fromEntries(Object.entries(c.files ?? {}).map(([n, code]) => [path.join(dir, n), code])) };
  const options = optionsFor(Object.keys(inMemory));
  const program = createProgram(inMemory, options, [fileName]);
  const caseDiagnostics = compilerDiagnostics(program, fileName).map(d => `TS${d.code}`);
  const byVariant = Object.fromEntries(
    Object.entries(rules).map(([variant, rule]) => {
      const run = (typed: boolean) => {
        try {
          const typedProgram = typed ? createProgram(inMemory, options, [fileName]) : undefined;
          return lint(c.code, fileName, parse(c.code, fileName, typedProgram), rule, c.options).map(r => `${r.line}:${r.column} ${r.messageId}`);
        } catch (error) {
          const message = String((error as Error).message);
          // v1.0.0 to v1.3.0 require type information.
          if (message.includes('requires type information')) {
            return 'requires-type-information';
          }
          if (/Configuration for rule|should NOT have additional properties|must NOT have additional properties|Value .* should be|must be/.test(message)) {
            return 'config-error';
          }
          throw error;
        }
      };
      return [variant, { typed: run(true), untyped: run(false) }];
    }),
  );
  const probes = c.probe ? { undefined: probe(c.probe, 'undefined'), void: probe(c.probe, 'void') } : undefined;
  return { ...c, caseDiagnostics, probes, results: byVariant };
});

fs.mkdirSync(outDir, { recursive: true });
fs.writeFileSync(path.join(outDir, 'cases.json'), JSON.stringify({ environment: environment(), results }, null, 2) + '\n');

const csvEscape = (value: unknown) => {
  const text = String(value);
  return /[",\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
};
const rows = [['id', 'category', 'expect', 'basis', 'mode', 'variant', 'typed', 'untyped', 'probe_void', 'probe_undefined', 'tsc']];
for (const r of results) {
  for (const variant of variants) {
    const { typed, untyped } = r.results[variant];
    const show = (x: string[] | string) => (typeof x === 'string' ? x : x.length ? x.join(' | ') : 'none');
    rows.push([r.id, r.category, String(r.expect), r.basis, r.mode, variant, show(typed), show(untyped), r.probes?.void ?? '', r.probes?.undefined ?? '', r.caseDiagnostics.join(' ') || 'ok']);
  }
}
fs.writeFileSync(path.join(outDir, 'cases.csv'), rows.map(row => row.map(csvEscape).join(',')).join('\n') + '\n');
console.log(`${results.length} cases x ${variants.length} variants written to ${outDir}`);
