// Process-level cold start (report Section 10.4, experiment D). Every sample
// is a new Node.js process that builds the scenario's program, lints it once
// with no rules (ESLint's own first-run costs), and then lints it with the
// variant twice: the first lint runs the rule's code for the first time in
// the process (interpreted, before the JIT has optimized it) on a program
// whose caches are empty; the second reuses the program.
//
// Usage: node --experimental-strip-types coldstart.mts <processes> <scenario,...> <variant,...> <out.json>
import { execFileSync } from 'node:child_process';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { fileURLToPath } from 'node:url';

const self = fileURLToPath(import.meta.url);

if (process.argv[2] === '--child') {
  const [, , , scenarioName, variant] = process.argv;
  const { getScenarios } = await import('../benchmarks/scenarios.mts');
  const { getStressScenarios } = await import('../benchmarks/scenarios2.mts');
  const { createProgram, linter, loadRule, parse } = await import('./lib/harness.mts');
  const scenario = [...getScenarios(), ...getStressScenarios()].find(s => s.name === scenarioName)!;
  const dir = path.join('/virtual', scenario.name);
  const inMemory = Object.fromEntries(Object.entries(scenario.files).map(([n, code]) => [path.join(dir, n), code]));
  const files = Object.entries(inMemory).map(([fileName, code]) => ({ code, fileName }));
  const program = createProgram(inMemory);
  program.getTypeChecker();
  const parsed = files.map(f => parse(f.code, f.fileName, program));
  const rule = variant === 'empty' ? undefined : loadRule(variant);
  const lintAll = (withRule: boolean) => {
    const start = performance.now();
    let reports = 0;
    for (const [index, { code, fileName }] of files.entries()) {
      const messages = linter.verify(
        code,
        [
          {
            files: ['**/*.ts'],
            languageOptions: { parser: { parseForESLint: () => parsed[index] } },
            ...(withRule && rule ? { plugins: { b: { rules: { r: rule } } }, rules: { 'b/r': 'error' } } : {}),
          },
        ] as never,
        fileName,
      );
      if (messages.some(m => m.fatal || m.ruleId == null)) {
        throw new Error(messages[0].message);
      }
      reports += messages.length;
    }
    return { ms: performance.now() - start, reports };
  };
  lintAll(false);
  const first = lintAll(true);
  const second = lintAll(true);
  process.stdout.write(JSON.stringify({ firstMs: first.ms, reports: first.reports, secondMs: second.ms }));
  process.exit(0);
}

const [processesArg, scenarioArg, variantArg, out] = process.argv.slice(2);
const processes = Number(processesArg);
const variants = ['empty', ...variantArg.split(',')];
const results: Record<string, Record<string, { firstMs: number[]; reports: number; secondMs: number[] }>> = {};
const median = (xs: number[]) => {
  const s = [...xs].sort((a, b) => a - b);
  return s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2;
};
for (const scenario of scenarioArg.split(',')) {
  results[scenario] = {};
  for (let i = 0; i < processes; i++) {
    // Alternate the order of variants between rounds.
    for (const variant of i % 2 ? [...variants].reverse() : variants) {
      const output = execFileSync(process.execPath, ['--experimental-strip-types', '--no-warnings', self, '--child', scenario, variant], { encoding: 'utf8', env: process.env });
      const sample = JSON.parse(output);
      const entry = (results[scenario][variant] ??= { firstMs: [], reports: sample.reports, secondMs: [] });
      entry.firstMs.push(sample.firstMs);
      entry.secondMs.push(sample.secondMs);
    }
  }
  console.log(`${scenario.padEnd(24)} ${variants.map(v => `${v} ${median(results[scenario][v].firstMs).toFixed(1)}/${median(results[scenario][v].secondMs).toFixed(1)}ms`).join(' | ')}`);
}
fs.writeFileSync(out, JSON.stringify({ finishedAt: new Date().toISOString(), node: process.version, processes, results, variants }, null, 1) + '\n');
