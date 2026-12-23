// Whether the rule's program caches are released with their program
// (report Section 9.3). For each variant, programs are created one after
// another, the scenario is linted with each, and every program is then
// dropped. A FinalizationRegistry records which programs were collected, and
// the heap is measured after a full GC: with the last program alive, and
// after it is dropped, and after ESLint's reference to the last file is
// replaced. Linting with no rule ("empty") is the reference.
//
// Usage: node --expose-gc --experimental-strip-types memory-release.mts <programs> <scenario> <variant,...> <out.json>
import * as fs from 'node:fs';
import * as path from 'node:path';
import * as v8 from 'node:v8';

import { getScenarios } from '../benchmarks/scenarios.mts';
import { getStressScenarios } from '../benchmarks/scenarios2.mts';
import { createProgram, linter, loadRule, parse } from './lib/harness.mts';

const gc = (globalThis as any).gc as () => void;
const fullGc = async () => {
  // Finalization callbacks run in a later task, after a collection.
  for (let i = 0; i < 3; i++) {
    gc();
    await new Promise(resolve => setImmediate(resolve));
  }
};
const heapMB = () => v8.getHeapStatistics().used_heap_size / 2 ** 20;

const [countArg, scenarioName, variantArg, out] = process.argv.slice(2);
const count = Number(countArg);
const scenario = [...getScenarios(), ...getStressScenarios()].find(s => s.name === scenarioName)!;
const dir = path.join('/virtual', scenario.name);
const inMemory = Object.fromEntries(Object.entries(scenario.files).map(([n, code]) => [path.join(dir, n), code]));
const files = Object.entries(inMemory).map(([fileName, code]) => ({ code, fileName }));

const results: Record<string, unknown> = {};
for (const variant of ['empty', ...variantArg.split(',')]) {
  const rule = variant === 'empty' ? undefined : loadRule(variant);
  const collected = new Set<number>();
  const registry = new FinalizationRegistry<number>(id => collected.add(id));
  await fullGc();
  const heapStart = heapMB();
  const heapWithProgram: number[] = [];
  for (let id = 0; id < count; id++) {
    let program: import('typescript').Program | undefined = createProgram(inMemory);
    registry.register(program, id);
    let parsed: unknown[] | undefined = files.map(f => parse(f.code, f.fileName, program));
    for (const [index, { code, fileName }] of files.entries()) {
      linter.verify(
        code,
        [
          {
            files: ['**/*.ts'],
            languageOptions: { parser: { parseForESLint: () => parsed![index] } },
            ...(rule ? { plugins: { m: { rules: { r: rule } } }, rules: { 'm/r': 'error' } } : {}),
          },
        ] as never,
        fileName,
      );
    }
    await fullGc();
    heapWithProgram.push(heapMB() - heapStart);
    program = undefined;
    parsed = undefined;
  }
  await fullGc();
  const heapAfterRelease = heapMB() - heapStart;
  const collectedBeforeFlush = collected.size;
  // ESLint's Linter keeps the SourceCode of the last file it linted
  // (Linter#getSourceCode), which references that file's program. Linting an
  // empty file without type information replaces it.
  linter.verify('', [{ files: ['**/*.ts'] }] as never, '/virtual/flush.ts');
  await fullGc();
  const heapAfterFlush = heapMB() - heapStart;
  results[variant] = {
    collectedPrograms: collected.size,
    collectedProgramsBeforeFlush: collectedBeforeFlush,
    createdPrograms: count,
    heapAfterFlushMB: heapAfterFlush,
    heapAfterReleaseMB: heapAfterRelease,
    heapWithProgramMB: heapWithProgram,
    uncollected: [...Array(count).keys()].filter(id => !collected.has(id)),
  };
  console.log(`${variant.padEnd(16)} collected ${collectedBeforeFlush}/${count} programs, ${collected.size}/${count} after the flush; heap with a program alive ${heapWithProgram.map(x => x.toFixed(1)).join(' ')} MB; after release ${heapAfterRelease.toFixed(1)} MB, after the flush ${heapAfterFlush.toFixed(1)} MB`);
}
fs.writeFileSync(out, JSON.stringify({ count, node: process.version, results, scenario: scenarioName }, null, 1) + '\n');
