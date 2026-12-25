#!/usr/bin/env python3
"""Summarizes the evaluation of the revisions made after bd0fe74d3.

Reads results/raw/subsequent-revisions (five builds: the controls v2.0.0 and
bd0fe74d3, the public head fc90becff, and the two local experiments
fc90becff-shared and fc90becff-selective) and writes
results/summaries/subsequent-revisions.{md,json}. The source of the two local
experiments is not published, so a rerun may lack them; they are then left out.
The script stops if a control differs from the record in
results/raw/post-review.

Usage: summarize-subsequent-revisions.py       (no arguments; paths are fixed)
"""
import collections
import json
import pathlib
import statistics

root = pathlib.Path(__file__).resolve().parents[2]
new, old = root / 'results/raw/subsequent-revisions', root / 'results/raw/post-review'
load = lambda path: json.loads(path.read_text())
measured = load(new / 'correctness/cases.json')['results'][0]['results']
BUILDS = ['v2.0.0', 'bd0fe74d3', 'fc90becff', *(v for v in ('fc90becff-shared', 'fc90becff-selective') if v in measured)]
CONTROLS = BUILDS[:2]


def same(what, a, b):
    if a != b:
        raise SystemExit(f'control differs from the record: {what}')


out = {}

# The 97 cases.
cases, record = load(new / 'correctness/cases.json')['results'], {c['id']: c for c in load(old / 'correctness/cases.json')['results']}
out['suite'] = {}
for v in BUILDS:
    n, missed = collections.Counter(), []
    for c in cases:
        if v in CONTROLS:
            same(f"{c['id']} {v}", c['results'][v], record[c['id']]['results'][v])
        if c['expect'] != 'ambiguous':
            got = bool(c['results'][v]['typed'])
            n[('TP' if got else 'FN') if c['expect'] else ('FP' if got else 'TN')] += 1
            missed += [c['id']] if c['expect'] and not got else []
    out['suite'][v] = {**{k: n[k] for k in ('TP', 'FP', 'TN', 'FN')}, 'precision': round(n['TP'] / (n['TP'] + n['FP']), 3), 'recall': round(n['TP'] / (n['TP'] + n['FN']), 3), 'missed': missed}

# Rest parameters, review cases and probes.
shapes, before = load(new / 'correctness/tuple-rest.json')['results'], {s['id']: s for s in load(old / 'correctness/tuple-rest.json')['results']}
for s in shapes:
    for v in CONTROLS:
        same(f"{s['id']} {v}", s['reports'][v], before[s['id']]['reports'][v])
out['tupleRestDifferentFromReviewed'] = {v: sum(s['reports'][v] != s['reports']['v2.0.0'] for s in shapes) for v in BUILDS}
symptoms, before = load(new / 'review/review-symptoms.json')['results'], {(r['id'], r['variant']): r for r in load(old / 'review/review-symptoms.json')['results']}
for r in symptoms:
    if r['variant'] in CONTROLS:
        same(f"{r['id']} {r['variant']}", r['outcome'], before[r['id'], r['variant']]['outcome'])
out['reviewCasesNotAsExpected'] = {v: [r['id'] for r in symptoms if r['variant'] == v and not r['agrees']] for v in BUILDS}
probes, before = load(new / 'review/probes.json')['results'], {p['id']: p for p in load(old / 'review/probes.json')['results']}
for p in probes:
    for v in CONTROLS:
        same(f"{p['id']} {v}", p['outcomes'][v], before[p['id']]['outcomes'][v])
out['probesNotAsExpected'] = {v: [p['id'] for p in probes if p['outcomes'][v] != p['expect']] for v in BUILDS}

# Real code: every unit is compared with the record of bd0fe74d3, whose
# reports were scored against the classification.
out['realCode'] = {}
for corpus in ('sources', 'libs', 'packages', 'tests'):
    data, record = load(new / f'realworld/{corpus}.json'), load(old / f'realworld/{corpus}.json')
    key = lambda u: (u['name'], json.dumps(u['options']), u['typed'])
    earlier = {key(u): u for u in record['units']}
    for u in data['units']:
        if key(u) in earlier:
            for v in CONTROLS:
                same(f"{u['name'][:60]} {v}", u['results'][v], earlier[key(u)]['results'][v])
        elif corpus != 'tests':
            raise SystemExit(f"{u['name']} is not in the record")
    out['realCode'][corpus] = {'occurrences': data['occurrences'], 'unitsDifferentFromBd0fe74d3': {v: sum(u['results'][v] != u['results']['bd0fe74d3'] for u in data['units']) for v in BUILDS},
                               'reportsOnVoidTypeArgumentsAndDefaults': {v: data['summary'][v]['reportsOnVoidTypeArgumentsAndDefaults'] for v in BUILDS}}

# The four sets of programs written for these revisions.
programs = load(new / 'cases.json')['results']
out['sets'] = {}
for name in ('fields', 'finite', 'endless', 'many-fields'):
    chosen = [c for c in programs if c['set'] == name]
    wrong = {v: {'falseReports': [], 'missedReports': [], 'didNotFinish': []} for v in BUILDS}
    for c in chosen:
        if c['compiler']:
            raise SystemExit(f"{c['id']} does not compile")
        for v, o in c['outcomes'].items():
            if not isinstance(o, str):
                wrong[v]['didNotFinish'].append(c['id'])
            elif c['expect'] != 'ends' and o != c['expect']:
                wrong[v]['falseReports' if o == 'report' else 'missedReports'].append(c['id'])
    out['sets'][name] = {'programs': len(chosen), 'expectReport': sum(c['expect'] == 'report' for c in chosen), 'wrong': wrong}
out['heapExhausted'] = [c['id'] for c in programs if 'heapExhaustedMb' in (c['outcomes']['v2.0.0'] if isinstance(c['outcomes']['v2.0.0'], dict) else {})]

# Depth: overflows of the compiler alone and with the rule.
out['depth'] = [{'nested': d['nested'], **{v: o if isinstance(o, str) else 'compiles' if o == [] else 'stack overflow' for v, o in d['outcomes'].items()}} for d in load(new / 'depth.json')['results']]

# Cost.
def costs(path):
    return [{'id': c['id'], 'description': c['description'], 'medianMs': {v: round(statistics.median(t), 1) for v, t in c['ms'].items()},
                'rangeMs': {v: [round(min(t), 1), round(max(t), 1)] for v, t in c['ms'].items()}, 'rounds': len(next(iter(c['ms'].values()))),
                'medianHeapGrowthMb': {v: round(statistics.median(h), 1) for v, h in c['heapGrowthMb'].items()}} for c in load(path)['results']]


# The report uses cost-idle.json. The first run, cost.json, was made on a loaded machine and is kept as a record.
out['cost'] = costs(new / 'cost-idle.json')
if (new / 'cost.json').exists():
    out['costUnderLoad'] = costs(new / 'cost.json')
(root / 'results/summaries/subsequent-revisions.json').write_text(json.dumps(out, indent=1) + '\n')


def table(header, rows):
    return '\n'.join(['| ' + ' | '.join(map(str, r)) + ' |' for r in [header, ['---'] * len(header), *rows]]) + '\n'


text = ['# Revisions after bd0fe74d3', '', 'Generated by `experiments/scripts/summarize-subsequent-revisions.py`. `fc90becff` is the public head of pull request #13433 on 2026-12-23. '
        '`fc90becff-shared` and `fc90becff-selective` are local experiments: they are not part of the pull request, and their source is not published. The results of `v2.0.0` and `bd0fe74d3` equal the earlier record.', '',
        '## Correctness suite, typed', '', table(['Build', 'TP', 'FP', 'TN', 'FN', 'Precision', 'Recall', 'Missed'], [[v, *(s[k] for k in ('TP', 'FP', 'TN', 'FN')), f"{s['precision']:.3f}", f"{s['recall']:.3f}", ' '.join(s['missed'])] for v, s in out['suite'].items()]),
        '## Review cases and probes that are not as expected', '', table(['Build', 'Review cases (15)', 'Probes (12)'], [[v, ' '.join(out['reviewCasesNotAsExpected'][v]) or 'none', ' '.join(out['probesNotAsExpected'][v]) or 'none'] for v in BUILDS]),
        '## Real code', '', table(['Corpus', 'Occurrences', 'Reports on them, every build', 'Units that differ from bd0fe74d3'], [[k, c['occurrences'], ' / '.join(str(c['reportsOnVoidTypeArgumentsAndDefaults'][v]) for v in BUILDS), sum(c['unitsDifferentFromBd0fe74d3'].values())] for k, c in out['realCode'].items() if k != 'tests'] + [['tests', '', '', sum(out['realCode']['tests']['unitsDifferentFromBd0fe74d3'].values())]]),
        '## Programs written for these revisions', '']
for name, s in out['sets'].items():
    text += [f"### {name}: {s['programs']} programs" + (f", {s['expectReport']} require a report" if name != 'endless' else ', the analysis must end'), '',
             table(['Build', 'False reports', 'Missed reports', 'Did not finish'], [[v, *(f'{len(x)} ({" ".join(x)})' if x else 0 for x in s['wrong'][v].values())] for v in BUILDS])]
text += [f"`v2.0.0` exhausts a heap of 1024 MB on {' '.join(out['heapExhausted'])} and overflows the stack on the other endless programs.", '', '## Nesting depth, a new process for each entry', '',
         table(['Nested types', *(k for k in out['depth'][0] if k != 'nested')], [list(d.values()) for d in out['depth']])]
for key, note in (('cost', 'Measured on 2026-12-25 on the idle machine (1-minute load average 2 to 3); the builds took turns in every round.'),
                  ('costUnderLoad', 'A first run on 2026-12-23, on a loaded machine. The load was not stored with the results; the 1-minute load average, read four times between start and end, was 13.6 to 26.2. The report does not use these times.')):
    if key in out:
        builds = [v for v in (*BUILDS[1:], 'fc90becff-member', 'fc90becff-member-selective') if v in out[key][0]['medianMs']]
        text += [f"## Cost of one lint, median of {out[key][0]['rounds']} rounds" + (', under load' if key == 'costUnderLoad' else ''), '', note, '',
                 table(['Program', *(f'{v}: ms' for v in builds), *(f'{v}: heap growth, MB' for v in builds)], [[f"{c['id']} {c['description']}", *(c['medianMs'][v] for v in builds), *(c['medianHeapGrowthMb'][v] for v in builds)] for c in out[key]])]
(root / 'results/summaries/subsequent-revisions.md').write_text('\n'.join(text))
print('\n'.join(text))
