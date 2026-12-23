#!/usr/bin/env python3
"""Summarizes the timed benchmark suites (report Chapter 10).

Reads results/raw/benchmarks/*.json (written by bench.mts, coldstart.mts and
memory-release.mts through run-benchmarks.sh) and writes:

  results/processed/benchmarks.csv          one row per suite, scenario, spec
  results/processed/benchmark-counters.csv  cache counters of the instrumented build
  results/processed/coldstart.csv           first and second lint of fresh processes
  results/processed/memory.csv              program release and heap measurements
  results/processed/backends.csv            experiment J: test results per parser backend
  results/summaries/benchmarks.json         the same data, keyed for the figures
  results/summaries/benchmarks.md           the tables quoted in Chapter 10

Times are wall-clock milliseconds of the Linter.verify calls. "Overhead" is a
spec's median minus the median of "empty" (Linter.verify with no rule) for
the same scenario. No value is extrapolated or smoothed.
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'results' / 'raw' / 'benchmarks'
PROCESSED = ROOT / 'results' / 'processed'
SUMMARIES = ROOT / 'results' / 'summaries'
SUITES = ['synthetic', 'syntax', 'depth', 'graph', 'shared', 'files', 'options', 'realistic']
MEMORY_SCENARIOS = ['multi-file', 'lib-types', 'deep-chain-negative']
COUNTER_KEYS = ['checkers', 'programs', 'typeArguments', 'queries', 'queryCacheHits',
                'usesComputed', 'usesCacheHits', 'visited', 'edges', 'unresolved', 'defaults', 'reports']


def speed_limit(machine):
    match = re.search(r'CPU_Speed_Limit = (\d+)', machine.get('thermal', ''))
    return int(match.group(1)) if match else None


def median(values):
    ordered = sorted(values)
    n = len(ordered)
    return (ordered[n // 2] if n % 2 else (ordered[n // 2 - 1] + ordered[n // 2]) / 2) if n else None


def percentile(values, p):
    # Linear interpolation between closest ranks, as in bench.mts.
    ordered = sorted(values)
    if not ordered:
        return None
    rank = (len(ordered) - 1) * p
    low = int(rank)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (rank - low)


def fmt(value, digits=1):
    return 'n/a' if value is None else f'{value:.{digits}f}'


def load_suites():
    suites = {}
    for suite in SUITES:
        path = RAW / f'{suite}.json'
        if path.exists():
            suites[suite] = json.loads(path.read_text())
    return suites


def rows_for(suites):
    rows, counter_rows = [], []
    for suite, data in suites.items():
        for result in data['results']:
            stats = result['stats']
            empty = stats.get('empty')
            for spec in data['environment']['specs']:
                if spec not in stats:
                    continue
                s = stats[spec]
                row = {
                    'suite': suite,
                    'scenario': result['name'],
                    'files': result['files'],
                    'program_per_file': result['programPerFile'],
                    'spec': spec,
                    'reports': result['reports'].get(spec),
                    'n': s['coldMs']['n'],
                }
                for metric, key in [('cold', 'coldMs'), ('warm', 'warmMs')]:
                    for stat in ['median', 'p25', 'p75', 'p90', 'p95', 'min', 'max', 'mean', 'sd']:
                        row[f'{metric}_{stat}_ms'] = round(s[key][stat], 3)
                row['cold_cpu_median_ms'] = round(s['coldCpuMs']['median'], 3)
                row['allocated_median_mb'] = round(s['allocatedMB']['median'], 3)
                row['retained_median_mb'] = round(s['retainedMB']['median'], 3)
                row['cold_overhead_ms'] = round(s['coldMs']['median'] - empty['coldMs']['median'], 3) if empty else None
                row['warm_overhead_ms'] = round(s['warmMs']['median'] - empty['warmMs']['median'], 3) if empty else None
                rows.append(row)
            for preset, counters in result['counters'].items():
                counter_rows.append({'suite': suite, 'scenario': result['name'], 'preset': preset,
                                     **{k: counters.get(k) for k in COUNTER_KEYS}})
    return rows, counter_rows


def coldstart_rows():
    path = RAW / 'coldstart.json'
    if not path.exists():
        return [], None
    data = json.loads(path.read_text())
    rows = []
    for scenario, variants in data['results'].items():
        for variant in data['variants']:
            v = variants[variant]
            row = {'scenario': scenario, 'variant': variant, 'processes': data['processes'], 'reports': v['reports']}
            for key, name in [('firstMs', 'first'), ('secondMs', 'second')]:
                for stat, p in [('median', None), ('p25', 0.25), ('p75', 0.75), ('p95', 0.95)]:
                    value = median(v[key]) if p is None else percentile(v[key], p)
                    row[f'{name}_{stat}_ms'] = round(value, 3)
            rows.append(row)
    return rows, data


def memory_rows():
    rows = []
    for scenario in MEMORY_SCENARIOS:
        path = RAW / f'memory-{scenario}.json'
        if not path.exists():
            continue
        data = json.loads(path.read_text())
        for variant, v in data['results'].items():
            heap = v['heapWithProgramMB']
            rows.append({
                'scenario': scenario, 'variant': variant, 'programs': v['createdPrograms'],
                'collected_before_flush': v['collectedProgramsBeforeFlush'],
                'collected_after_flush': v['collectedPrograms'],
                'uncollected_ids': ' '.join(map(str, v['uncollected'])),
                'heap_with_program_median_mb': round(median(heap), 3),
                'heap_with_program_min_mb': round(min(heap), 3),
                'heap_with_program_max_mb': round(max(heap), 3),
                'heap_after_release_mb': round(v['heapAfterReleaseMB'], 3),
                'heap_after_flush_mb': round(v['heapAfterFlushMB'], 3),
            })
    return rows


def backend_rows():
    # Experiment J (backends.sh): vitest JSON reports, one per commit, backend
    # and repetition.
    rows, skipped = [], {}
    directory = ROOT / 'results' / 'raw' / 'backends'
    for path in sorted(directory.glob('*.json')):
        commit, backend, repetition = path.stem.rsplit('-', 2)
        data = json.loads(path.read_text())
        seconds = {f['name'].rsplit('/', 1)[-1]: round((f['endTime'] - f['startTime']) / 1000, 2)
                   for f in data['testResults']}
        rows.append({'commit': commit, 'backend': backend, 'repetition': int(repetition),
                     'passed': data['numPassedTests'], 'failed': data['numFailedTests'],
                     'skipped': data['numPendingTests'] + data.get('numTodoTests', 0),
                     'total': data['numTotalTests'], 'success': data['success'],
                     **{f'seconds {name}': value for name, value in sorted(seconds.items())}})
        for f in data['testResults']:
            for t in f['assertionResults']:
                if t['status'] != 'passed':
                    skipped.setdefault((commit, backend), set()).add(f"{t['status']}: `{' '.join((t.get('fullName') or t['title']).split())[:160]}`")
    return rows, skipped


def write_csv(path, rows):
    if not rows:
        return
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def index(rows):
    return {(r['suite'], r['scenario'], r['spec']): r for r in rows}


def cell(r, metric='cold'):
    if r is None:
        return '–'
    return f"{r[f'{metric}_median_ms']:.1f} [{r[f'{metric}_p25_ms']:.1f}–{r[f'{metric}_p75_ms']:.1f}]"


def table(header, body):
    lines = ['| ' + ' | '.join(header) + ' |', '|' + '---|' * len(header)]
    lines += ['| ' + ' | '.join(str(c) for c in row) + ' |' for row in body]
    return '\n'.join(lines)


def markdown(suites, rows, counter_rows, cold_rows, cold_data, mem_rows, back_rows, back_skipped):
    ix = index(rows)
    out = ['# Timed benchmarks (report Chapter 10)', '',
           'Medians of wall-clock milliseconds of the `Linter.verify` calls, with the interquartile '
           'range in brackets. "Cold" is the first lint with a new `ts.Program` (in a process whose '
           'JIT has warmed up on earlier iterations); "warm" is the median of three further lints with '
           'the same program. Overhead is a median minus the median of `empty` (no rule). Reports are '
           'the diagnostics of the rule under test.', '']
    out.append('## Machine state per suite\n')
    body = []
    for suite, data in suites.items():
        env = data['environment']
        body.append([suite, env['warmup'], env['iterations'], env['startedAt'], env['finishedAt'],
                     ' '.join(f'{x:.2f}' for x in env['machineBefore']['loadavg']),
                     ' '.join(f'{x:.2f}' for x in env['machineAfter']['loadavg']),
                     speed_limit(env['machineBefore']), speed_limit(env['machineAfter'])])
    out.append(table(['Suite', 'Warm-up', 'Measured', 'Started', 'Finished', 'Load before (1/5/15 min)',
                      'Load after', 'CPU_Speed_Limit before', 'after'], body))
    env0 = next(iter(suites.values()))['environment']
    out.append(f"\nNode {env0['node']}, ESLint {env0['eslint']}, parser {env0['parser']}, TypeScript "
               f"{env0['typescript']}, {env0['machineBefore']['cpu']}, {env0['machineBefore']['memoryGB']} GB, "
               f"{env0['machineBefore']['os']}.\n")

    def suite_table(suite, title, specs, metric='cold'):
        if suite not in suites:
            return
        data = suites[suite]
        out.append(f'## {title}\n')
        header = ['Scenario'] + [f'{s} {metric}' for s in specs] + [f'reports ({s})' for s in specs if s != 'empty']
        body = []
        for result in data['results']:
            name = result['name']
            body.append([name] + [cell(ix.get((suite, name, s)), metric) for s in specs]
                        + [result['reports'].get(s, '–') for s in specs if s != 'empty'])
        out.append(table(header, body) + '\n')

    synthetic_specs = suites['synthetic']['environment']['specs'] if 'synthetic' in suites else []
    # A: baseline vs final.
    if 'synthetic' in suites:
        out.append('## A. Baseline versus v2.0.0 (synthetic suite)\n')
        body = []
        for result in suites['synthetic']['results']:
            name = result['name']
            e, b, f = (ix.get(('synthetic', name, s)) for s in ['empty', 'baseline', 'v2.0.0'])
            body.append([name, cell(e), cell(b), cell(f), fmt(b['cold_overhead_ms']), fmt(f['cold_overhead_ms']),
                         cell(b, 'warm'), cell(f, 'warm'), fmt(b['warm_overhead_ms']), fmt(f['warm_overhead_ms']),
                         result['reports']['baseline'], result['reports']['v2.0.0']])
        out.append(table(['Scenario', 'empty cold', 'baseline cold', 'v2.0.0 cold', 'baseline overhead',
                          'v2.0.0 overhead', 'baseline warm', 'v2.0.0 warm', 'baseline warm overhead',
                          'v2.0.0 warm overhead', 'reports baseline', 'reports v2.0.0'], body) + '\n')
    suite_table('synthetic', 'B. Milestones, cold (synthetic suite)', synthetic_specs, 'cold')
    suite_table('synthetic', 'B. Milestones, warm (synthetic suite)', synthetic_specs, 'warm')
    if 'syntax' in suites:
        suite_table('syntax', 'C. Syntax-only versus type-aware, cold', suites['syntax']['environment']['specs'], 'cold')
        suite_table('syntax', 'C. Syntax-only versus type-aware, warm', suites['syntax']['environment']['specs'], 'warm')
    if 'synthetic' in suites:
        out.append('## D. Cold versus warm (synthetic suite, medians)\n')
        body = []
        for result in suites['synthetic']['results']:
            name = result['name']
            row = [name]
            for s in ['baseline', 'v1.2.0', 'v1.3.0', 'v2.0.0']:
                r = ix[('synthetic', name, s)]
                row.append(f"{r['cold_median_ms']:.1f} / {r['warm_median_ms']:.1f}")
            body.append(row)
        out.append(table(['Scenario', 'baseline cold / warm', 'v1.2.0 cold / warm', 'v1.3.0 cold / warm',
                          'v2.0.0 cold / warm'], body) + '\n')
    if cold_rows:
        out.append(f"## D. First lint of a fresh process ({cold_data['processes']} processes per variant)\n")
        body = [[r['scenario'], r['variant'],
                 f"{r['first_median_ms']:.1f} [{r['first_p25_ms']:.1f}–{r['first_p75_ms']:.1f}]",
                 f"{r['second_median_ms']:.1f} [{r['second_p25_ms']:.1f}–{r['second_p75_ms']:.1f}]",
                 r['reports']] for r in cold_rows]
        out.append(table(['Scenario', 'Variant', 'first lint', 'second lint (same process and program)',
                          'reports'], body) + '\n')
    for suite, title in [('depth', 'E. Nesting depth'), ('graph', 'F. Type-parameter graphs'),
                         ('shared', 'G. Shared declarations'), ('files', 'H. Files per program'),
                         ('realistic', 'I. Realistic project (eslint-plugin sources)'),
                         ('options', 'K. Configuration and allowlists')]:
        if suite in suites:
            specs = suites[suite]['environment']['specs']
            suite_table(suite, f'{title}, cold', specs, 'cold')
            suite_table(suite, f'{title}, warm', specs, 'warm')

    out.append('## Cache counters of the instrumented v2.0.0 build\n')
    out.append('One lint of each scenario with `v2.0.0-counters` (Appendix E). `queries` are '
               '`typeParameterAcceptsVoid` calls, `queryCacheHits` those answered by the per-program '
               'cache, `usesComputed` the calls of `getTypeParameterUses`, `visited` the nodes dequeued '
               'by the breadth-first search and `edges` the pass-through edges followed.\n')
    body = []
    for r in counter_rows:
        hit = f"{r['queryCacheHits'] / r['queries']:.3f}" if r['queries'] else 'n/a'
        body.append([r['suite'], r['scenario'], r['preset']] + [r[k] for k in COUNTER_KEYS] + [hit])
    out.append(table(['Suite', 'Scenario', 'Preset'] + COUNTER_KEYS + ['query hit rate'], body) + '\n')

    if back_rows:
        out.append('## J. Parser backends (rule tests and no-unnecessary-type-arguments tests)\n')
        versions = (ROOT / 'results' / 'raw' / 'backends' / 'versions.txt').read_text().strip().splitlines()
        out.append('Versions: ' + '; '.join(versions) + '.\n')
        keys = [k for k in back_rows[0] if k.startswith('seconds ')]
        body = [[r['commit'], r['backend'], r['repetition'], r['passed'], r['failed'], r['skipped'], r['total'],
                 r['success']] + [r.get(k, '–') for k in keys] for r in back_rows]
        out.append(table(['Commit', 'Backend', 'Run', 'passed', 'failed', 'skipped', 'total', 'success'] + keys,
                         body) + '\n')
        for (commit, backend), titles in sorted(back_skipped.items()):
            out.append(f'Not passed in {commit} on {backend} (union over the repetitions): ' + '; '.join(sorted(titles)) + '\n')
        provenance = ROOT / 'results' / 'raw' / 'backends' / 'provenance.txt'
        if provenance.exists():
            out.append('Provenance of the shared workspace build:\n\n```\n' + provenance.read_text().strip() + '\n```\n')
    if mem_rows:
        out.append('## Memory: release of programs and heap (10 programs per variant)\n')
        out.append('Heap is `used_heap_size` after full collections, relative to the start of each variant. '
                   'The variants run in one process in the order listed; the first variant after `empty` '
                   'also pays one-time code and inline-cache costs.\n')
        body = [[r['scenario'], r['variant'], f"{r['collected_before_flush']}/{r['programs']}",
                 f"{r['collected_after_flush']}/{r['programs']}", r['uncollected_ids'] or '–',
                 f"{r['heap_with_program_median_mb']:.2f} [{r['heap_with_program_min_mb']:.2f}–{r['heap_with_program_max_mb']:.2f}]",
                 f"{r['heap_after_release_mb']:.2f}", f"{r['heap_after_flush_mb']:.2f}"] for r in mem_rows]
        out.append(table(['Scenario', 'Variant', 'collected before flush', 'after flush', 'uncollected ids',
                          'heap with a program alive, median [min–max] MB', 'after release MB',
                          'after flush MB'], body) + '\n')
    return '\n'.join(out) + '\n'


def main():
    suites = load_suites()
    if not suites:
        sys.exit('no benchmark results in ' + str(RAW))
    rows, counter_rows = rows_for(suites)
    cold_rows, cold_data = coldstart_rows()
    mem_rows = memory_rows()
    back_rows, back_skipped = backend_rows()
    PROCESSED.mkdir(parents=True, exist_ok=True)
    SUMMARIES.mkdir(parents=True, exist_ok=True)
    write_csv(PROCESSED / 'benchmarks.csv', rows)
    write_csv(PROCESSED / 'benchmark-counters.csv', counter_rows)
    write_csv(PROCESSED / 'coldstart.csv', cold_rows)
    write_csv(PROCESSED / 'memory.csv', mem_rows)
    write_csv(PROCESSED / 'backends.csv', back_rows)
    summary = {
        'environment': {suite: data['environment'] for suite, data in suites.items()},
        'rows': rows, 'counters': counter_rows, 'coldstart': cold_rows, 'memory': mem_rows,
        'backends': back_rows,
    }
    (SUMMARIES / 'benchmarks.json').write_text(json.dumps(summary, indent=1) + '\n')
    (SUMMARIES / 'benchmarks.md').write_text(markdown(suites, rows, counter_rows, cold_rows, cold_data, mem_rows,
                                                                 back_rows, back_skipped))
    print(f'{len(rows)} timing rows, {len(counter_rows)} counter rows, {len(cold_rows)} cold-start rows, '
          f'{len(mem_rows)} memory rows')


if __name__ == '__main__':
    main()
