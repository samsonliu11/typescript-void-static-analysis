#!/usr/bin/env python3
"""Summarizes the evaluation of the limits on classes with many members.

Reads results/raw/many-members and writes results/summaries/many-members.{md,json}.
The builds fc90becff-* (except fc90becff-limit-5000) and design-* are local
experiments whose source is not published under these names (fc90becff-member has
the source tree of the public commit cbd1deb0a); a rerun without them is summarized
too. The script stops if a published build decides differently from the record
in results/raw/subsequent-revisions. The runs of one kind may be spread over
several files: random-*.json, cost*.json, memory*.json and designs-cost*.json.
The folder under-load has an earlier series of the last three. If it exists, it
is summarized too and must agree in the types and reports.

Usage: summarize-many-members.py       (no arguments; paths are fixed)
"""
import collections
import json
import pathlib
import statistics

root = pathlib.Path(__file__).resolve().parents[2]
new, old = root / 'results/raw/many-members', root / 'results/raw/subsequent-revisions'
load = lambda path: json.loads(path.read_text())
every = lambda pattern: [load(p) for p in sorted(new.glob(pattern))]
PUBLISHED, CANDIDATE = ['bd0fe74d3', 'fc90becff'], 'fc90becff-member'
out = {}


def same(what, a, b):
    if a != b:
        raise SystemExit(f'control differs from the record: {what}')


# The earlier datasets, with the two published builds as controls.
part = new / 'candidate'
cases, record = (load(base / 'correctness/cases.json')['results'] for base in (part, old))
BUILDS = [*PUBLISHED, *(v for v in cases[0]['results'] if v not in PUBLISHED)]
earlier = out['earlierDatasets'] = {v: {} for v in BUILDS}
for v in BUILDS:
    n, missed = collections.Counter(), []
    for c, r in zip(cases, record):
        same('order of the cases', c['id'], r['id'])
        if v in PUBLISHED:
            same(f"{c['id']} {v}", c['results'][v], r['results'][v])
        if c['expect'] != 'ambiguous':
            got = bool(c['results'][v]['typed'])
            n[('TP' if got else 'FN') if c['expect'] else ('FP' if got else 'TN')] += 1
            missed += [c['id']] if c['expect'] and not got else []
    earlier[v]['suite'] = {**{k: n[k] for k in ('TP', 'FP', 'TN', 'FN')}, 'precision': round(n['TP'] / (n['TP'] + n['FP']), 3), 'recall': round(n['TP'] / (n['TP'] + n['FN']), 3), 'missed': missed}
shapes, record = load(part / 'correctness/tuple-rest.json')['results'], {s['id']: s for s in load(old / 'correctness/tuple-rest.json')['results']}
symptoms = [r for f in sorted((part / 'review').glob('review-symptoms*.json')) for r in load(f)['results']]
before = load(old / 'review/review-symptoms.json')['results']
before = {(r['id'], r['variant']): r['outcome'] for r in before}
probes, known = load(part / 'review/probes.json')['results'], {p['id']: p for p in load(old / 'review/probes.json')['results']}
programs, written = load(part / 'cases.json')['results'], {c['id']: c for c in load(old / 'cases.json')['results']}
for v in BUILDS:
    if v in PUBLISHED:
        for s in shapes:
            same(f"{s['id']} {v}", s['reports'][v], record[s['id']]['reports'][v])
        for r in symptoms:
            if r['variant'] == v:
                same(f"{r['id']} {v}", r['outcome'], before[r['id'], v])
        for p in probes:
            same(f"{p['id']} {v}", p['outcomes'][v], known[p['id']]['outcomes'][v])
        for c in programs:
            same(f"{c['id']} {v}", c['outcomes'][v], written[c['id']]['outcomes'][v])
    earlier[v]['tupleRestDifferentFromFc90becff'] = sum(s['reports'][v] != s['reports']['fc90becff'] for s in shapes)
    earlier[v]['reviewCasesNotAsExpected'] = [r['id'] for r in symptoms if r['variant'] == v and not r['agrees']]
    earlier[v]['probesNotAsExpected'] = [p['id'] for p in probes if p['outcomes'][v] != p['expect']]
    earlier[v]['sets'] = {}
    for name in ('fields', 'finite', 'endless', 'many-fields'):
        chosen = [c for c in programs if c['set'] == name]
        earlier[v]['sets'][name] = {
            'programs': len(chosen),
            'missed': [c['id'] for c in chosen if c['expect'] == 'report' and c['outcomes'][v] == 'accept'],
            'falseReports': [c['id'] for c in chosen if c['expect'] == 'accept' and c['outcomes'][v] == 'report'],
            'didNotFinish': [c['id'] for c in chosen if not isinstance(c['outcomes'][v], str)]}
    earlier[v]['realCode'] = {}
for corpus in ('libs', 'packages', 'sources', 'tests'):
    data, record = load(part / f'realworld/{corpus}.json'), load(old / f'realworld/{corpus}.json')
    key = lambda u: (u['name'], json.dumps(u['options']), u['typed'])
    known_units = {key(u): u['results'] for u in record['units']}
    same(f'units of {corpus}', sorted(map(str, known_units)), sorted(str(key(u)) for u in data['units']))
    for v in BUILDS:
        reference = v if v in PUBLISHED else 'fc90becff'
        different = sum(u['results'][v] != known_units[key(u)][reference] for u in data['units'])
        if v in PUBLISHED:
            same(f'{corpus} {v}', different, 0)
        earlier[v]['realCode'][corpus] = {'uses': data['occurrences'], 'reports': data['summary'][v]['reportsOnVoidTypeArgumentsAndDefaults'], 'unitsDifferentFromFc90becff': different}
out['depth'] = [{'nested': d['nested'], **{v: o if isinstance(o, str) else 'compiles' if o == [] else 'stack overflow' for v, o in d['outcomes'].items()}} for d in load(part / 'depth.json')['results']]
if (part / 'backends.json').exists():
    out['parserBackends'] = load(part / 'backends.json')

# Decisions on the programs with many members or many declarations.
order = {name: i for i, name in enumerate(('boundary', 'total', 'adversarial', 'shared', 'order', 'ordinary'))}
number = lambda p: (order[p['set']], [int(x) for x in p['id'][1:].split('.')])
decisions = load(new / 'decisions.json')
decided = decisions['results']
ALL = list(decided[0]['outcomes'])
out['decisions'] = {}
for name in ('boundary', 'total', 'adversarial', 'shared', 'order', 'ordinary'):
    chosen = [p for p in decided if p['set'] == name]
    entry = out['decisions'][name] = {'programs': len(chosen), 'withOtherOrders': sum(p['orders'] for p in chosen), 'expectReport': sum(p['expect'] == 'report' for p in chosen),
                                      'expectAccept': sum(p['expect'] == 'accept' for p in chosen), 'notCompiled': [p['id'] for p in chosen if p['compiler'] and p['compiler'] != 'stack overflow'],
                                      'compilerOverflows': [p['id'] for p in chosen if p['compiler'] == 'stack overflow'], 'builds': {}}
    for v in ALL:
        got = {p['id']: p['outcomes'][v] for p in chosen}
        entry['builds'][v] = {
            'missed': [p['id'] for p in chosen if p['expect'] == 'report' and 'accept' in got[p['id']]],
            'falseReports': [p['id'] for p in chosen if p['expect'] == 'accept' and 'report' in got[p['id']]],
            'stackOverflow': [i for i, o in got.items() if 'stack overflow' in o],
            'notFinished': [i for i, o in got.items() if 'not finished' in o],
            'dependsOnOrder': [i for i, o in got.items() if len(o) > 1]}
runs = every('random-*.json')
out['random'] = {**{k: sum(r[k] for r in runs) for k in ('classes', 'notCompiled', 'toReport', 'toAccept')}, 'seeds': [r['seed'] for r in runs],
                 'missed': {v: sum(r['missed'][v] for r in runs) for v in runs[0]['missed']}, 'falseReports': {v: sum(r['falseReports'][v] for r in runs) for v in runs[0]['falseReports']}}


trees = load(new / 'real-class-types.json')['results']
out['realClasses'] = {'trees': trees, **{k: sum(t[k] for t in trees) for k in ('files', 'typeParameters', 'withInferredTypes', 'withInferredFields')},
                      **{k: max(t[k] for t in trees) for k in ('mostInferredMembers', 'mostTypesOfOneDeclaration', 'mostTypes')}}


# Cost: medians; instructions without those of a process that only makes the program.
def costs(results):
    rows = []
    for r in results:
        by = collections.defaultdict(list)
        for run in r['runs']:
            by[run['build']].append(run)
        counted = all(x['instructions'] is not None for x in r['runs'])  # only macOS gives instructions
        base = statistics.median(x['instructions'] for x in by['none']) if counted else 0
        row = {'id': r['id'], 'set': r['set'], 'description': r['description'], 'load': [min(x['load'] for x in r['runs']), max(x['load'] for x in r['runs'])], 'builds': {}}
        for v, x in by.items():
            if v == 'none':
                continue
            same(f"{r['id']} {v}: types differ between rounds", len({(y['types'], y['reports']) for y in x}), 1)
            middle = lambda k: statistics.median(y[k] for y in x)
            net = [(y['instructions'] - base) / 1e9 for y in x] if counted else [float('nan')]
            row['builds'][v] = {
                'runs': len(x), 'reports': x[0]['reports'], 'types': x[0]['types'], 'instantiations': x[0]['instantiations'],
                'instructionsBillion': round(statistics.median(net), 1), 'instructionsRange': [round(min(net), 1), round(max(net), 1)],
                'cpuMs': round(middle('cpuMs')), 'cpuRangeMs': [round(min(y['cpuMs'] for y in x)), round(max(y['cpuMs'] for y in x))],
                'elapsedMs': round(middle('elapsedMs')), 'elapsedRangeMs': [round(min(y['elapsedMs'] for y in x)), round(max(y['elapsedMs'] for y in x))],
                'peakHeapGrowthMb': round(middle('peakHeapGrowthMb')),
                'peakHeapGrowthRangeMb': [round(min(y['peakHeapGrowthMb'] for y in x)), round(max(y['peakHeapGrowthMb'] for y in x))],
                'keptHeapMb': round(middle('keptHeapMb')), 'peakResidentMb': round(middle('peakResidentMb'))}
        rows.append(row)
    return rows


def series(folder, name):
    parts = every(f'{folder}{name}*.json')
    if not parts:
        return None
    programs = {}
    for p in sorted((p for f in parts for p in costs(f['results'])), key=number):
        if p['id'] in programs:  # further builds of the same program, measured in another process
            q = programs[p['id']]
            same(f"{p['id']}: a build in two files of {folder}{name}", q['builds'].keys() & p['builds'].keys(), set())
            q['builds'].update(p['builds'])
            q['load'] = [min(q['load'][0], p['load'][0]), max(q['load'][1], p['load'][1])]
        else:
            programs[p['id']] = p
    machine = {**parts[0]['machine'], 'startedAt': min(f['machine']['startedAt'] for f in parts), 'finishedAt': max(f['machine']['finishedAt'] for f in parts)}
    return {'machine': machine, 'nodeFlags': parts[0]['nodeFlags'], 'programs': list(programs.values())}


KINDS = ('cost', 'memory', 'designs-cost')
for name in KINDS:
    if data := series('', name):
        out[name] = data
        if loaded := series('under-load/', name):
            out[f'{name}-under-load'] = loaded
            before = {p['id']: p['builds'] for p in loaded['programs']}
            for p in data['programs']:
                for v in p['builds'].keys() & before.get(p['id'], {}).keys():
                    for k in ('types', 'instantiations', 'reports'):
                        same(f"{k} of {p['id']} {v} under load", p['builds'][v][k], before[p['id']][v][k])
(root / 'results/summaries/many-members.json').write_text(json.dumps(out, indent=1) + '\n')


def table(header, rows):
    return '\n'.join(['| ' + ' | '.join(map(str, r)) + ' |' for r in [header, ['---'] * len(header), *rows]]) + '\n'


ids = lambda x: f'{len(x)} ({" ".join(x)})' if 0 < len(x) <= 14 else len(x)
text = ['# Limits on classes with many members', '', 'Generated by `experiments/scripts/summarize-many-members.py` from `results/raw/many-members`. `bd0fe74d3` and `fc90becff` are published commits of pull request #13433. '
        '`fc90becff-member` is the local commit `a30589dd9`; the same source tree was published later as `cbd1deb0a`, the submitted candidate. All other builds are local experiments that are not part of the pull request and whose source is not published.', '',
        '## Earlier datasets', '', 'The published builds decide as in the earlier record.', '',
        table(['Build', 'TP', 'FP', 'TN', 'FN', 'Recall', 'Review cases (15) wrong', 'Probes (12) wrong', 'Fields (36) false', 'Finite (17) missed', 'Endless (10) no end', 'Many fields (8) missed'],
              [[v, *(e['suite'][k] for k in ('TP', 'FP', 'TN', 'FN')), f"{e['suite']['recall']:.3f}", ids(e['reviewCasesNotAsExpected']), ids(e['probesNotAsExpected']), len(e['sets']['fields']['falseReports']),
                ids(e['sets']['finite']['missed']), len(e['sets']['endless']['didNotFinish']), ids(e['sets']['many-fields']['missed'])] for v, e in earlier.items()]),
        table(['Corpus', 'Uses', *(f'{v}: reports' for v in BUILDS), *(f'{v}: units that differ from fc90becff' for v in BUILDS[2:])],
              [[c, earlier['fc90becff']['realCode'][c]['uses'], *(earlier[v]['realCode'][c]['reports'] for v in BUILDS), *(earlier[v]['realCode'][c]['unitsDifferentFromFc90becff'] for v in BUILDS[2:])] for c in ('libs', 'packages', 'sources', 'tests')]),
        '## Decisions', '', f"*Not finished*: the lint of one program took longer than {decisions['limitMs'] // 60_000} minutes and was given up.", '']
for name, d in out['decisions'].items():
    text += [f"### {name}: {d['programs']} programs, {d['withOtherOrders']} with other orders of the members; {d['expectReport']} require a report, {d['expectAccept']} require none", '',
             table(['Build', 'Missed', 'False reports', 'Stack overflow', 'Not finished', 'Depends on the order'], [[v, *(ids(b[k]) for k in ('missed', 'falseReports', 'stackOverflow', 'notFinished', 'dependsOnOrder'))] for v, b in d['builds'].items()])]
r = out['random']
text += [f"### random: {r['classes']} classes, {r['toReport']} to report and {r['toAccept']} to accept by the published search with a limit of 5,000, {r['notCompiled']} left out because they do not compile", '',
         table(['Build', 'Missed', 'False reports'], [[v, r['missed'][v], r['falseReports'][v]] for v in r['missed']])]
text += ['## Real classes', '', 'Types that the search of `fc90becff` expands for each type parameter of real source code. Its limit is 50 types from one declaration for all members together.', '',
         table(['Source tree', 'Files', 'Type parameters', 'with inferred types', 'with inferred fields', 'Most inferred members', 'Most types of one declaration', 'Most types'],
               [[t['tree'], t['files'], t['typeParameters'], t['withInferredTypes'], t['withInferredFields'], t['mostInferredMembers'], t['mostTypesOfOneDeclaration'], t['mostTypes']] for t in trees])]
TITLES = {'cost': 'Cost of one lint', 'memory': 'Memory with a semi-space of 512 MB', 'designs-cost': 'Cost of the rejected designs'}
for name, title in [*TITLES.items(), *((f'{k}-under-load', f'{t}, under heavy load') for k, t in TITLES.items())]:
    if name not in out:
        continue
    data = out[name]
    loads = [p['load'] for p in data['programs']]
    note = 'This earlier series only shows how the load changes the results. The report does not use it for comparisons.' if name.endswith('load') else 'The builds took turns in every round.'
    text += [f'## {title}', '', f"{data['machine']['cpu']}, {data['machine']['memoryGb']} GB, {data['machine']['startedAt'][:16]}Z to {data['machine']['finishedAt'][:16]}Z, 1-minute load average {min(x[0] for x in loads):.1f} to {max(x[1] for x in loads):.1f}. "
             f'Medians; the range of the runs in brackets. Instructions are those of the process, with loading the rule, minus those of a process that only makes the program. Times and heap growth are those of the lint alone. {note}', '',
             table(['Program', 'Build', 'Runs', 'Reports', 'Types', 'Instructions, billions', 'CPU time, ms', 'Elapsed, ms', 'Peak heap growth, MB', 'Kept heap, MB', 'Peak resident set, MB'],
                   [[f"{p['id']} {p['description']}", v, b['runs'], b['reports'], f"{b['types']:,}", '{} [{}, {}]'.format(b['instructionsBillion'], *b['instructionsRange']), '{:,} [{:,}, {:,}]'.format(b['cpuMs'], *b['cpuRangeMs']),
                     '{:,} [{:,}, {:,}]'.format(b['elapsedMs'], *b['elapsedRangeMs']), '{} [{}, {}]'.format(b['peakHeapGrowthMb'], *b['peakHeapGrowthRangeMb']), b['keptHeapMb'], b['peakResidentMb']] for p in data['programs'] for v, b in p['builds'].items()])]
(root / 'results/summaries/many-members.md').write_text('\n'.join(text))
print('\n'.join(text))
