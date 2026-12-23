// Checks the traversal of figure fig05-traversal with the instrumented build
// (experiments/regression/counters.patch): the counters after linting
// `Result<void>` alone, and after also linting `Chain<void>`.
import * as fs from 'node:fs';
import * as path from 'node:path';

import { lintSnippet, loadRule } from './lib/harness.mts';

const declarations = fs.readFileSync(path.join(import.meta.dirname, '../datasets/explain-figure-examples.ts'), 'utf8');
const rule = loadRule('v2.0.0-counters');
for (const uses of ['type Q = Result<void>;', 'type Q = Result<void>;\ntype Q2 = Chain<void>;']) {
  const counters = (globalThis as any).__noInvalidVoidTypeCounters ?? {};
  for (const key in counters) counters[key] = 0;
  const reports = lintSnippet(`${declarations}\n${uses}`, rule, undefined, true);
  console.log(JSON.stringify(uses), '=>', JSON.stringify((globalThis as any).__noInvalidVoidTypeCounters), 'reports', JSON.stringify(reports.map(r => `${r.line}:${r.column}`)));
}
