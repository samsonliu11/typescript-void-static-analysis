// Benchmarks rule variants on identical inputs in one process (report
// Chapter 10, experiments A-H and K).
//
// For every scenario, iteration and variant, in a shuffled order:
//   1. a fresh ts.Program is created (library SourceFiles are shared between
//      programs, as a language service document registry shares them; each
//      program has its own checker) and every file is parsed;
//   2. the files are linted once with no rules, which pays one-time costs of
//      a fresh AST;
//   3. cold: the files are linted with the variant, measuring the wall-clock
//      and CPU (user + system) time of the Linter.verify calls, bytes
//      allocated, and heap retained after a full GC while the program is
//      alive;
//   4. warm: the files are linted three more times with the same program
//      (the rule's program cache and the checker's caches are populated); the
//      median is recorded.
// "empty" is Linter.verify with no rules. "Cold" here is a new program in a
// process whose JIT has warmed up on earlier iterations; coldstart.mts
// measures the first lint of a fresh process. After timing, the instrumented
// build (v2.0.0-counters) lints each scenario once to count cache events;
// its reports must equal v2.0.0's.
//
// Variant specs: <variant>[:untyped][#<option preset>], e.g. v2.0.0:untyped
// or v2.0.0#allow-40-names (presets in ../benchmarks/scaling.mts).
//
// Usage: node --expose-gc --experimental-strip-types bench.mts
//          <suite> <warmup> <iterations> <spec,...> <out.json>
// Suites: synthetic realistic syntax depth graph shared files options
import { execFileSync } from 'node:child_process';
import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';
import * as v8 from 'node:v8';

import { depthScenario, chainScenario, cycleScenario, hubScenario, sharedScenario, filesPerProgramScenario, optionsScenario, optionPresets } from '../benchmarks/scaling.mts';
import { getScenarios } from '../benchmarks/scenarios.mts';
import { getStressScenarios } from '../benchmarks/scenarios2.mts';
import { compilerOptions, createProgram, environment, linter, loadRule, parse, REPO, ts } from './lib/harness.mts';

const gc = (globalThis as any).gc as (() => void) | undefined;
if (!gc) {
  throw new Error('run with --expose-gc');
}
const fullGc = () => {
  gc!();
  gc!();
};
const now = () => Number(process.hrtime.bigint()) / 1e6;
const usedHeap = () => v8.getHeapStatistics().used_heap_size;
const allocated = () => v8.getHeapStatistics().total_allocated_bytes;

interface Spec {
  label: string;
  options: object | undefined;
  rule: unknown;
  typed: boolean;
}

function parseSpec(label: string): Spec {
  if (label === 'empty') {
    return { label, options: undefined, rule: undefined, typed: true };
  }
  const [head, preset] = label.split('#');
  const [variant, mode] = head.split(':');
  if (preset && !(preset in optionPresets)) {
    throw new Error(`unknown option preset ${preset}`);
  }
  return { label, options: preset ? optionPresets[preset] : undefined, rule: loadRule(variant), typed: mode !== 'untyped' };
}

type File = { code: string; fileName: string };

function lintAll(parsed: unknown[], files: File[], spec: Spec) {
  let reports = 0;
  let ms = 0;
  let cpuMs = 0;
  for (const [index, { code, fileName }] of files.entries()) {
    const config = [
      {
        files: ['**/*.ts'],
        languageOptions: { parser: { parseForESLint: () => parsed[index] } },
        linterOptions: { reportUnusedDisableDirectives: 'off' },
        ...(spec.rule
          ? { plugins: { bench: { rules: { rule: spec.rule } } }, rules: { 'bench/rule': ['error', ...(spec.options ? [spec.options] : [])] } }
          : {}),
      },
    ];
    const start = now();
    const cpuStart = process.cpuUsage();
    const messages = linter.verify(code, config as never, fileName);
    const cpu = process.cpuUsage(cpuStart);
    ms += now() - start;
    cpuMs += (cpu.user + cpu.system) / 1000;
    const fatal = messages.find(m => m.fatal || m.ruleId == null);
    if (fatal) {
      throw new Error(`${spec.label} ${fileName}: ${fatal.message}`);
    }
    reports += messages.filter(m => m.ruleId === 'bench/rule').length;
  }
  return { cpuMs, ms, reports };
}

function quantile(sorted: number[], p: number) {
  const i = (sorted.length - 1) * p;
  const lo = Math.floor(i);
  const hi = Math.ceil(i);
  return sorted[lo] + (sorted[hi] - sorted[lo]) * (i - lo);
}

function stats(samples: number[]) {
  const sorted = [...samples].sort((a, b) => a - b);
  const mean = samples.reduce((a, b) => a + b, 0) / samples.length;
  const sd = Math.sqrt(samples.reduce((a, b) => a + (b - mean) ** 2, 0) / Math.max(1, samples.length - 1));
  return { max: sorted.at(-1)!, mean, median: quantile(sorted, 0.5), min: sorted[0], n: samples.length, p25: quantile(sorted, 0.25), p75: quantile(sorted, 0.75), p90: quantile(sorted, 0.9), p95: quantile(sorted, 0.95), sd };
}

// Deterministic shuffle, so the order of variants is reproducible.
let seed = 12345;
const random = () => (seed = (seed * 1103515245 + 12345) % 2 ** 31) / 2 ** 31;
const shuffle = <T,>(items: T[]) => {
  const copy = [...items];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
};

const [suite, warmupArg, iterationsArg, specArg, out] = process.argv.slice(2);
const warmup = Number(warmupArg);
const iterations = Number(iterationsArg);
const specs = ['empty', ...specArg.split(',').filter(Boolean)].map(parseSpec);
const counted = loadRule('v2.0.0-counters');
const countersOf = () => (globalThis as any).__noInvalidVoidTypeCounters as Record<string, number> | undefined;

interface Unit {
  description: string;
  files: File[];
  /** Makes the programs for one run: one for all files, or one per file. */
  makePrograms: () => import('typescript').Program[];
  name: string;
  programPerFile: boolean;
}

function measure(unit: Unit) {
  const samples: Record<string, Record<string, number[]>> = {};
  const reports: Record<string, number> = {};
  const add = (label: string, key: string, value: number) => ((samples[label] ??= {})[key] ??= []).push(value);

  for (let iteration = 0; iteration < warmup + iterations; iteration++) {
    const record = iteration >= warmup;
    for (const spec of shuffle(specs)) {
      fullGc();
      const programs = spec.typed ? unit.makePrograms() : [];
      programs.forEach(p => p.getTypeChecker());
      const parsed = unit.files.map((f, i) => parse(f.code, f.fileName, spec.typed ? programs[unit.programPerFile ? i : 0] : undefined));
      lintAll(parsed, unit.files, { ...spec, rule: undefined });
      fullGc();
      const heapBefore = usedHeap();
      const allocatedBefore = allocated();
      const cold = lintAll(parsed, unit.files, spec);
      const allocatedBytes = allocated() - allocatedBefore;
      fullGc();
      const retainedBytes = usedHeap() - heapBefore;
      const warm: number[] = [];
      for (let i = 0; i < 3; i++) {
        fullGc();
        warm.push(lintAll(parsed, unit.files, spec).ms);
      }
      if (record) {
        add(spec.label, 'coldMs', cold.ms);
        add(spec.label, 'coldCpuMs', cold.cpuMs);
        add(spec.label, 'warmMs', stats(warm).median);
        add(spec.label, 'allocatedMB', allocatedBytes / 2 ** 20);
        add(spec.label, 'retainedMB', retainedBytes / 2 ** 20);
        reports[spec.label] = cold.reports;
      }
    }
  }

  // Cache events of v2.0.0 for every option preset measured, from one cold run.
  const counters: Record<string, Record<string, number>> = {};
  for (const spec of specs.filter(s => s.rule && s.typed)) {
    const preset = spec.label.split('#')[1] ?? 'default';
    if (counters[preset]) {
      continue;
    }
    const programs = unit.makePrograms();
    const parsed = unit.files.map((f, i) => parse(f.code, f.fileName, programs[unit.programPerFile ? i : 0]));
    const c = countersOf();
    if (c) {
      for (const k in c) c[k] = 0;
    }
    const run = lintAll(parsed, unit.files, { ...spec, label: 'v2.0.0-counters', rule: counted });
    counters[preset] = { ...countersOf()!, reports: run.reports };
  }

  const result = {
    counters,
    description: unit.description,
    files: unit.files.length,
    name: unit.name,
    programPerFile: unit.programPerFile,
    reports,
    samples,
    stats: Object.fromEntries(Object.entries(samples).map(([label, byKey]) => [label, Object.fromEntries(Object.entries(byKey).map(([k, v]) => [k, stats(v)]))])),
  };
  console.log(
    `${unit.name.padEnd(30)} ` +
      specs.map(s => `${s.label} ${result.stats[s.label].coldMs.median.toFixed(1)}/${result.stats[s.label].warmMs.median.toFixed(1)}ms r${reports[s.label]}`).join(' | '),
  );
  return result;
}

function syntheticUnit(scenario: { name: string; description: string; files: Record<string, string>; programPerFile?: boolean }): Unit {
  const dir = path.join('/virtual', scenario.name);
  const inMemory = Object.fromEntries(Object.entries(scenario.files).map(([n, code]) => [path.join(dir, n), code]));
  const files = Object.entries(inMemory).map(([fileName, code]) => ({ code, fileName }));
  const check = createProgram(inMemory);
  const unresolved = ts.getPreEmitDiagnostics(check).filter(d => d.code === 2307 || d.code === 2305);
  if (unresolved.length) {
    throw new Error(`${scenario.name}: ${unresolved.length} unresolved imports`);
  }
  const programPerFile = scenario.programPerFile ?? false;
  return {
    description: scenario.description,
    files,
    makePrograms: () =>
      programPerFile
        ? files.map(f => createProgram(inMemory, compilerOptions, [f.fileName]))
        : [createProgram(inMemory)],
    name: scenario.name,
    programPerFile,
  };
}

function scenariosOf(suiteName: string) {
  const only = process.env.SCENARIOS?.split(',');
  const pick = <T extends { name: string }>(list: T[]) => list.filter(s => !only || only.includes(s.name));
  switch (suiteName) {
    case 'synthetic':
      return pick([...getScenarios(), ...getStressScenarios()]);
    case 'syntax':
      return pick([...getScenarios(), ...getStressScenarios()].filter(s => ['calls', 'lib-types', 'repeated-instantiation', 'distinct-generics', 'multi-file', 'return-voids', 'no-void'].includes(s.name)));
    case 'depth':
      return pick([1, 2, 4, 8, 16, 32, 64].map(depthScenario));
    case 'graph':
      return pick([
        ...[25, 50, 100, 200, 400, 800].flatMap(n => [chainScenario(n, false), chainScenario(n, true), cycleScenario(n)]),
        ...[50, 100, 200, 400, 800, 1600].map(hubScenario),
      ]);
    case 'shared':
      return pick([1, 5, 10, 20, 40, 80].map(sharedScenario));
    case 'files':
      return pick([filesPerProgramScenario(false), filesPerProgramScenario(true)]);
    case 'options':
      return pick([optionsScenario()]);
    default:
      throw new Error(`unknown suite ${suiteName}`);
  }
}

function machine() {
  const run = (cmd: string, args: string[]) => {
    try {
      return execFileSync(cmd, args, { encoding: 'utf8' }).trim();
    } catch {
      return 'unavailable';
    }
  };
  return {
    cpu: os.cpus()[0]?.model,
    cpus: os.cpus().length,
    loadavg: os.loadavg(),
    memoryGB: Math.round(os.totalmem() / 2 ** 30),
    os: `${os.type()} ${os.release()}`,
    thermal: run('pmset', ['-g', 'therm']).replace(/\s+/g, ' '),
  };
}

const startedAt = new Date().toISOString();
const machineBefore = machine();
const results = [];
if (suite === 'realistic') {
  const configPath = path.join(REPO, 'packages/eslint-plugin/tsconfig.build.json');
  const parsedConfig = ts.getParsedCommandLineOfConfigFile(configPath, {}, { ...ts.sys, onUnRecoverableConfigFileDiagnostic: () => {} })!;
  const files = parsedConfig.fileNames.filter(f => f.includes('/src/') && !f.endsWith('.d.ts')).map(fileName => ({ code: fs.readFileSync(fileName, 'utf8'), fileName }));
  results.push(
    measure({
      description: `the src files of the checkout's eslint-plugin package, one program (tsconfig.build.json)`,
      files,
      makePrograms: () => [ts.createProgram(parsedConfig.fileNames, parsedConfig.options)],
      name: `eslint-plugin-src-${files.length}-files`,
      programPerFile: false,
    }),
  );
} else {
  for (const scenario of scenariosOf(suite)) {
    results.push(measure(syntheticUnit(scenario)));
  }
}

fs.mkdirSync(path.dirname(out), { recursive: true });
fs.writeFileSync(
  out,
  JSON.stringify(
    {
      environment: { ...environment(), finishedAt: new Date().toISOString(), iterations, machineAfter: machine(), machineBefore, specs: specs.map(s => s.label), startedAt, suite, warmup },
      results,
    },
    null,
    1,
  ) + '\n',
);
