#!/usr/bin/env python3
"""Compares bd0fe74d3, the head of PR #13433 after the review, with v2.0.0.

Reads results/raw/post-review (runs of 2026-12-22/23, four builds: baseline,
v2.0.0, v2.0.0-allfixes and bd0fe74d3) and writes
results/summaries/post-review.{md,json}. The first three builds were measured
before, for report release 1.0.0; the script stops if any of their results
differs from that record, so that a difference of bd0fe74d3 can only come from
its code. The older files are read and never written.

Usage: summarize-post-review.py       (no arguments; paths are fixed)
"""
import collections
import csv
import json
import pathlib

root = pathlib.Path(__file__).resolve().parents[2]
new = root / 'results/raw/post-review'
old = root / 'results/raw'
HEAD, REVIEWED = 'bd0fe74d3', 'v2.0.0'
CONTROLS = ['baseline', 'v2.0.0', 'v2.0.0-allfixes']
BUILDS = [*CONTROLS, HEAD]


def load(path):
    return json.loads(path.read_text())


def same(what, a, b):
    if a != b:
        raise SystemExit(f'control differs from the record of release 1.0.0: {what}')


def rates(n):
    tp, fp, fn = n['TP'], n['FP'], n['FN']
    return {**{k: n[k] for k in ('TP', 'FP', 'TN', 'FN')}, 'precision': round(tp / (tp + fp), 3) if tp + fp else None, 'recall': round(tp / (tp + fn), 3) if tp + fn else None}


out = {}

# 1. The 97 cases of the correctness suite.
cases = load(new / 'correctness/cases.json')['results']
recorded = {c['id']: c for c in load(old / 'correctness/cases.json')['results']}
same('the cases themselves', [(c['id'], c['code'], c['expect']) for c in cases], [(c['id'], c['code'], c['expect']) for c in recorded.values()])
for c in cases:
    for v in CONTROLS:
        same(f"{c['id']} {v}", c['results'][v], recorded[c['id']]['results'][v])
suite = {}
for v in BUILDS:
    for mode in ('typed', 'untyped'):
        n, ids, ambiguous, not_run = collections.Counter(), collections.defaultdict(list), [], 0
        for c in cases:
            got = c['results'][v][mode]
            expect = c['expect']
            if isinstance(got, str):
                not_run += 1
                continue
            if expect == 'ambiguous':
                ambiguous += [c['id']] if got else []
                continue
            if mode == 'untyped' and c['mode'] == 'type-argument':
                expect = 0
            k = ('TP' if got else 'FN') if expect else ('FP' if got else 'TN')
            n[k] += 1
            ids[k].append(c['id'])
        suite[f'{v} {mode}'] = {**rates(n), 'missed': ids['FN'], 'false': ids['FP'], 'ambiguousReported': ambiguous, 'notRun': not_run}
changed = [{'id': c['id'], 'title': c['title'], 'mode': m, 'before': c['results'][REVIEWED][m], 'after': c['results'][HEAD][m]}
           for c in cases for m in ('typed', 'untyped') if c['results'][REVIEWED][m] != c['results'][HEAD][m]]
out['suite'] = {'cases': len(cases), 'ambiguous': sum(c['expect'] == 'ambiguous' for c in cases), 'results': suite, 'changedFromReviewed': changed}

# 2. The 18 tuple rest shapes.
shapes = load(new / 'correctness/tuple-rest.json')['results']
before = {s['id']: s for s in load(old / 'correctness/tuple-rest.json')['results']}
for s in shapes:
    for v in CONTROLS:
        same(f"{s['id']} {v}", s['reports'][v], before[s['id']]['reports'][v])
out['tupleRest'] = {'shapes': len(shapes), 'differFromReviewed': [s['id'] for s in shapes if s['reports'][HEAD] != s['reports'][REVIEWED]]}

# 3. The 15 cases made from the review, before and after.
symptoms = load(new / 'review/review-symptoms.json')['results']
record = {(r['id'], r['variant']): r for r in load(old / 'review/review-symptoms.json')['results']}
for r in symptoms:
    earlier = record.get((r['id'], r['variant']))
    if r['variant'] in CONTROLS:
        same(f"{r['id']} {r['variant']}", [earlier.get(k) for k in ('outcome', 'agrees', 'reports')], [r.get(k) for k in ('outcome', 'agrees', 'reports')])
REVIEW_BUILDS = ['baseline', REVIEWED, HEAD]
review = collections.OrderedDict()
for r in symptoms:
    if r['variant'] in REVIEW_BUILDS:
        entry = review.setdefault(r['id'], {'finding': 'RV' + r['defect'][1:], 'rule': r['rule'], 'expect': r['expect'], 'description': r['description'], 'builds': {}})
        entry['builds'][r['variant']] = {'outcome': r['outcome'], 'agrees': r['agrees'], 'reports': len(r['reports']) if 'reports' in r else None}
disagree = {v: [i for i, e in review.items() if not e['builds'][v]['agrees']] for v in REVIEW_BUILDS}
overflow = {v: [i for i, e in review.items() if e['builds'][v]['outcome'] == 'stack overflow'] for v in REVIEW_BUILDS}
out['review'] = {'cases': len(review), 'disagree': disagree, 'didNotFinish': overflow, 'perCase': review}

# 4. The probes written after reading the fixes.
probes = load(new / 'review/probes.json')['results']
out['probes'] = [{**{k: p[k] for k in ('id', 'kind', 'finding', 'expect', 'description', 'outcomes')}, 'compilerDiagnostics': len(p['diagnostics']),
                  'wrong': [v for v, o in p['outcomes'].items() if o != p['expect']]} for p in probes]

# 5. Real code: each occurrence is scored against the recorded ground truth.
with open(root / 'results/processed/realworld-occurrences.csv', newline='') as f:
    truth = list(csv.DictReader(f))
key = lambda corpus, file, o: (corpus, file, int(o['line']), int(o['column']), o['kind'])
expected = {key(r['corpus'], r['file'], r): r for r in truth}
if len(expected) != len(truth):
    raise SystemExit('two occurrences share a position')
n = {v: collections.Counter() for v in BUILDS}
real = {'occurrences': 0, 'corpora': {}}
sites = collections.Counter()
for corpus in ('sources', 'libs', 'packages'):
    data, earlier = load(new / f'realworld/{corpus}.json'), load(old / f'realworld/{corpus}.json')
    units = {(u['name'], json.dumps(u['options']), u['typed']): u for u in earlier['units']}
    same(f'{corpus}: units', len(units), len(data['units']))
    differ = 0
    for u in data['units']:
        e = units[(u['name'], json.dumps(u['options']), u['typed'])]
        for v in CONTROLS:
            same(f"{u['name']} {v}", u['results'][v], e['results'][v])
        differ += u['results'][HEAD] != u['results'][REVIEWED]
        for o in u['occurrences']:
            r = expected.pop(key(corpus, u['name'], o))
            real['occurrences'] += 1
            for v in BUILDS:
                reported = v in o['reportedBy']
                if v in CONTROLS:
                    same(f"{u['name']}:{o['line']}:{o['column']} {v}", reported, r[v] == '1')
                n[v]['ambiguous' if r['expect'] == 'ambiguous' else ('TP' if reported else 'FN') if r['expect'] == 'report' else ('FP' if reported else 'TN')] += 1
    sites.update(o['site'] for u in data['units'] for o in u['occurrences'])
    real['corpora'][corpus] = {'linted': data['lintedUnits'], 'stored': len(data['units']), 'occurrences': sum(len(u['occurrences']) for u in data['units']), 'unitsThatDiffer': differ}
if expected:
    raise SystemExit(f'{len(expected)} occurrences of the record were not found')
real['results'] = {v: {**rates(n[v]), 'ambiguous': n[v]['ambiguous']} for v in BUILDS}
real['sites'] = dict(sites)
real['files'] = len({(r['corpus'], r['file']) for r in truth})

# The rule's own tests: units are stored if some build reports on them, so the
# two runs store different sets; they are matched by name, options and mode.
data, earlier = load(new / 'realworld/tests.json'), load(old / 'realworld/tests.json')
identity = lambda u: (u['name'], json.dumps(u['options']), u['typed'])
units = {identity(u): u for u in earlier['units']}
common = [u for u in data['units'] if identity(u) in units]
for u in common:
    for v in CONTROLS:
        same(f"tests {u['name'][:40]} {v}", u['results'][v], units[identity(u)]['results'][v])
stored = {identity(u) for u in data['units']}
silent = [u for i, u in units.items() if i not in stored]
for u in silent:
    for v in CONTROLS:
        if u['results'][v] and not isinstance(u['results'][v], str):
            raise SystemExit(f"tests: {u['name']} has a report of {v} in the record but was not stored now")
real['tests'] = {'linted': data['lintedUnits'], 'stored': len(data['units']), 'storedBefore': len(units), 'common': len(common), 'notStoredNow': len(silent),
                 'unitsThatDiffer': sum(u['results'][HEAD] != u['results'][REVIEWED] for u in data['units'])}
out['realWorld'] = real

# 6. The budget: where it cuts off, what it costs, and how much of it is used.
boundary = load(new / 'budget/boundary.json')
bad = [d for d in boundary['diagnostics'] if d['diagnostics']]
if bad:
    raise SystemExit(f'programs that do not compile: {bad}')
runs = {('v2.0.0' if r['budget'] is None else r['budget']): r['results'] for r in boundary['runs']}
usage = load(new / 'budget/usage.json')
out['budget'] = {'usage': usage, 'boundary': {str(b): [{k: r.get(k) for k in ('shape', 'n', 'outcome')} | ({k: r['counters'][k] for k in ('expandedTypes', 'mostPerDeclaration', 'cutOffs')} if r.get('counters') else {}) for r in rs] for b, rs in runs.items()}}
for b, rs in runs.items():
    for r in rs:
        if r['shape'] == 'endless':
            want = 'stack overflow' if b == 'v2.0.0' else 'accept'
        else:
            want = 'report' if b == 'v2.0.0' or r['n'] <= b else 'accept'
        if r['outcome'] != want:
            raise SystemExit(f"budget {b}, {r['shape']} {r['n']}: {r['outcome']}, expected {want}")
        if r['shape'] == 'endless' and b != 'v2.0.0' and r['counters']['expandedTypes'] != b * r['n']:
            raise SystemExit('an endless type did not use exactly the budget of each declaration')

designs = load(new / 'budget/designs.json')
if any(r['diagnostics'] for r in designs['results']):
    raise SystemExit('a program of the comparison of designs does not compile')
out['designs'] = [{k: r[k] for k in ('id', 'description', 'expect', 'outcomes')} | {'wrong': [b for b, o in r['outcomes'].items() if (o != 'report' if r['expect'] == 'report' else o == 'stack overflow')]} for r in designs['results']]

(root / 'results/summaries/post-review.json').write_text(json.dumps(out, indent=1) + '\n')

mark = lambda e, v: 'as expected' if e['builds'][v]['agrees'] else f"**{e['builds'][v]['outcome']}**"
f3 = lambda x: 'n/a' if x is None else f'{x:.3f}'
lines = ['# bd0fe74d3 against v2.0.0', '', 'Generated by `experiments/scripts/summarize-post-review.py`. The results of the three other builds equal the record of report release 1.0.0.', '',
         f"## Correctness suite ({len(cases)} cases, {out['suite']['ambiguous']} ambiguous)", '', '| Build | Mode | TP | FP | TN | FN | Precision | Recall | Missed |', '|---|---|---|---|---|---|---|---|---|']
for name, r in suite.items():
    v, mode = name.split(' ')
    lines.append(f"| {v} | {mode} | {r['TP']} | {r['FP']} | {r['TN']} | {r['FN']} | {f3(r['precision'])} | {f3(r['recall'])} | {' '.join(r['missed'])} |")
lines += ['', 'Changed from v2.0.0 to bd0fe74d3: ' + ('; '.join(f"{c['id']} ({c['mode']}): {c['before']} to {c['after']}" for c in changed) or 'none') + '.',
          f"Tuple rest shapes that differ: {len(out['tupleRest']['differFromReviewed'])} of {len(shapes)}.", '',
          f'## Cases from the review ({len(review)})', '', '| Case | Finding | Expected | ' + ' | '.join(REVIEW_BUILDS) + ' |', '|---|---|---|' + '---|' * len(REVIEW_BUILDS)]
lines += [f"| {i} {e['description']} | {e['finding']} | {e['expect']} | " + ' | '.join(mark(e, v) for v in REVIEW_BUILDS) + ' |' for i, e in review.items()]
lines += ['', 'Not as expected: ' + '; '.join(f'{v}: {len(d)} ({" ".join(d) or "none"})' for v, d in disagree.items()) + '.',
          'Did not finish (stack overflow): ' + '; '.join(f'{v}: {" ".join(d) or "none"}' for v, d in overflow.items()) + '.', '',
          '## Probes', '', '| Probe | Finding | Expected | baseline | v2.0.0 | bd0fe74d3 |', '|---|---|---|---|---|---|']
lines += [f"| {p['id']} {p['description']} | {p['finding']} | {p['expect']} | " + ' | '.join(p['outcomes'][v] + (' (wrong)' if v in p['wrong'] else '') for v in ('baseline', REVIEWED, HEAD)) + ' |' for p in out['probes']]
lines += ['', f"## Real code ({real['occurrences']} occurrences in {real['files']} files)", '', '| Build | TP | FP | TN | FN | Ambiguous |', '|---|---|---|---|---|---|']
lines += [f"| {v} | {r['TP']} | {r['FP']} | {r['TN']} | {r['FN']} | {r['ambiguous']} |" for v, r in real['results'].items()]
lines += ['', '| Corpus | Linted | Stored | Occurrences | Units where bd0fe74d3 differs from v2.0.0 |', '|---|---|---|---|---|']
lines += [f"| {c} | {r['linted']} | {r['stored']} | {r['occurrences']} | {r['unitsThatDiffer']} |" for c, r in real['corpora'].items()]
lines += [f"| tests | {real['tests']['linted']} | {real['tests']['stored']} | | {real['tests']['unitsThatDiffer']} |", '',
          f"Of the tests corpus, {real['tests']['common']} stored units are common with the record of release 1.0.0 ({real['tests']['storedBefore']} stored), and {real['tests']['notStoredNow']} have no report of any build run now.", '']
lines += ['Syntax of the 1,377 occurrences: ' + ', '.join(f'{v} {k}' for k, v in sites.most_common()) + '.', '',
          '## What the experiments reach', '', '| Run | Type parameters analyzed | Function fields | Inferred return types searched | Types expanded | Most from one declaration | Cut off |', '|---|---|---|---|---|---|---|']
lines += [f"| {k} | {u['analyses']} | {u['functionFields']} | {u['inferredReturnTypes']} | {u['expandedTypes']} | {u['mostPerDeclaration']} | {u['cutOffs']} |" for k, u in usage.items()]
lines += ['', '## The budget', '', '| Shape | n | ' + ' | '.join('v2.0.0' if b == 'v2.0.0' else f'budget {b}' for b in runs) + ' |', '|---|---|' + '---|' * len(runs)]
lines += [f"| {r['shape']} | {r['n']} | " + ' | '.join(rs[i]['outcome'] + (f" ({rs[i]['counters']['expandedTypes']} expanded)" if rs[i].get('counters') else '') for rs in runs.values()) + ' |' for i, r in enumerate(runs['v2.0.0'])]
names = list(designs['results'][0]['outcomes'])
lines += ['', '## Three designs of the bound', '', '| Program | Expected | ' + ' | '.join(names) + ' |', '|---|---|' + '---|' * len(names)]
lines += [f"| {r['id']} {r['description']} | {r['expect']} | " + ' | '.join(o + (' (wrong)' if b in r['wrong'] else '') for b, o in r['outcomes'].items()) + ' |' for r in out['designs']]
lines += ['']
(root / 'results/summaries/post-review.md').write_text('\n'.join(lines))
print('\n'.join(lines))
