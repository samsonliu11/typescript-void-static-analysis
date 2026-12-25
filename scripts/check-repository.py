#!/usr/bin/env python3
"""Checks the repository: numbers, history, links, private data, checksums.

  numbers    recomputes the main figures from results/ and evidence/ and looks
             for them in the text of the English report, README and abstract
  languages  the Chinese editions of the report and the README have the same
             structure, labels, references, citations, code and values as the
             English ones
  history    compares the dates of the timeline and the milestones with the
             saved GitHub responses
  commits    every commit id in the text is known from the evidence
  links      relative links and anchors in the Markdown files resolve
  private    no e-mail addresses (except GitHub's noreply ones), home
             directories, tokens or session links
  citation   CITATION.cff has the fields that CFF 1.2.0 requires
  checksums  SHA256SUMS matches the files

Usage: check-repository.py [--write-checksums]
Exit status 1 if any check fails. Python standard library only.
"""
import collections
import csv
import gzip
import hashlib
import json
import pathlib
import re
import statistics
import sys

root = pathlib.Path(__file__).resolve().parents[1]
raw = root / 'evidence/github/raw'
failures, passed = [], collections.Counter()


def check(group, ok, message):
    passed[group] += bool(ok)
    if not ok:
        failures.append(f'{group}: {message}')


def load(path):
    return json.loads((root / path).read_text())


SKIP = {'.git', 'build', 'dist', '__pycache__'}
files = sorted(p for p in root.rglob('*') if p.is_file() and not SKIP & set(p.relative_to(root).parts) and p.name != '.DS_Store')
flat = lambda s: re.sub(r'\s+', ' ', re.sub(r'(?<!\\)%.*', '', s)).replace('~', ' ').replace(r'\,', ' ')
report = ' '.join(flat(p.read_text()) for d in ('sections', 'generated') for p in sorted((root / 'report/latex' / d).glob('*.tex')))
readme, abstract = flat((root / 'README.md').read_text()), flat((root / 'ABSTRACT.md').read_text())


def says(where, text):
    check('numbers', text in {'README': readme, 'ABSTRACT': abstract, 'report': report}[where], f'{where} does not contain {text!r}')


# Numbers: correctness, recounted from the raw outcomes and not the summary.
cases = load('results/raw/correctness/cases.json')['results']
decided = [c for c in cases if c['expect'] != 'ambiguous']
variants = list(cases[0]['results'])
summary = load('results/summaries/correctness.json')


def outcome(positive, reported):
    return ('TP' if reported else 'FN') if positive else ('FP' if reported else 'TN')


def rates(name):
    s = summary[f'{name} typed']
    return s['TP'] / (s['TP'] + s['FP']), s['TP'] / (s['TP'] + s['FN'])


for variant in variants:
    counted = collections.Counter()
    for case in decided:
        got = case['results'][variant]['typed']
        counted['notRun' if isinstance(got, str) else outcome(case['expect'] > 0, len(got) > 0)] += 1
    for kind in ('TP', 'FP', 'TN', 'FN', 'notRun'):
        value = summary[f'{variant} typed'][kind]
        check('numbers', counted[kind] == value, f'{variant}: {kind} is {value} in the summary, {counted[kind]} in the raw data')
(p0, r0), (p2, r2) = rates('baseline'), rates('v2.0.0')
for where in ('report', 'ABSTRACT'):
    says(where, f'suite of {len(cases)} cases, {len(decided)} of them decided')
    says(where, f'precision increases from {p0:.3f} for the baseline to {p2:.3f} for the reviewed version, and recall from {r0:.3f} to {r2:.3f}')
says('README', f'{len(cases)} cases in {len({c["category"] for c in cases})} categories, of which {len(decided)} are decided by the reference semantics and {len(cases) - len(decided)} are ambiguous')


def suite_row(label, n):
    rates = f"{n['TP'] / (n['TP'] + n['FP']):.3f} | {n['TP'] / (n['TP'] + n['FN']):.3f}"
    says('README', f"| {label} | {n['TP']} | {n['FP']} | {n['TN']} | {n['FN']} | {n['notRun']} | {rates} |")


for variant in ('baseline', 'v2.0.0'):
    suite_row(variant, summary[f'{variant} typed'])

# Numbers: real code, recounted from the occurrences.
real = load('results/summaries/realworld.json')['realworld']
occurrences = list(csv.DictReader((root / 'results/processed/realworld-occurrences.csv').open()))
total = len(occurrences)
for variant in variants:
    counted = collections.Counter(outcome(o['expect'] == 'report', int(o[variant]) > 0) for o in occurrences if o['expect'] != 'ambiguous')
    for kind in ('TP', 'FP', 'TN', 'FN'):
        check('numbers', counted[kind] == real[variant][kind], f'real code, {variant}: {kind} is {real[variant][kind]} in the summary, {counted[kind]} per occurrence')
must = sum(o['expect'] == 'report' for o in occurrences)
for where in ('ABSTRACT', 'README'):
    says(where, f'{total:,}')
says('ABSTRACT', f'finds all {must} that the semantics requires')
says('README', f"{total:,} `void` type arguments and defaults in {len({(o['corpus'], o['file']) for o in occurrences})} files, of which {sum(o['expect'] == 'ambiguous' for o in occurrences)} are ambiguous")
for variant, label, rates in (('baseline', 'baseline', 'n/a | 0.000'), ('v2.0.0', 'v2.0.0 and all later builds', '1.000 | 1.000')):
    n = real[variant]
    says('README', f"| {label} | {n['TP']} | {n['FP']} | {n['TN']:,} | {n['FN']} | {rates} |")

# Numbers: times.
bench = {(r['suite'], r['scenario'], r['spec']): r for r in csv.DictReader((root / 'results/processed/benchmarks.csv').open())}


def cold(suite, scenario, spec):
    return float(bench[suite, scenario, spec]['cold_median_ms'])


for label, key in (('without `void` type arguments', ('synthetic', 'no-void')), ('1,000 calls with `void` type arguments', ('synthetic', 'calls')),
                   ('248 source files of typescript-eslint', ('realistic', 'eslint-plugin-src-248-files'))):
    says('README', f"{label} | {cold(*key, 'baseline'):.1f} ms | {cold(*key, 'v2.0.0'):.1f} ms |")
before, after = (cold('synthetic', 'cross-file-forwarding', v) for v in ('v1.2.0', 'v1.3.0'))
says('ABSTRACT', f'from {round(before, -1):.0f} to {after:.0f} ms')
says('README', f'from {before:.1f} to {after:.1f} ms')
scenarios = {s for suite, s, _ in bench if suite == 'synthetic'}
overhead = max(cold('synthetic', s, 'v2.0.0') - cold('synthetic', s, 'baseline') for s in scenarios)
says('ABSTRACT', f'up to {round(overhead, -1):.0f} ms')
hub = ('graph', 'hub-1600')
says('ABSTRACT', f"{float(bench[(*hub, 'v2.0.0')]['cold_overhead_ms']):.0f} ms")
says('README', f"{cold(*hub, 'v2.0.0'):.1f} ms at v2.0.0 and {cold(*hub, 'baseline'):.1f} ms at the baseline")

# Numbers: pull request and CI.
pr, recheck = load('evidence/github/raw/pr-13433.json'), load('evidence/github/raw/status-recheck/pr-13433.json')
runs = load('evidence/github/raw/pr-13433-check-runs.json')
runs = runs['check_runs'] if isinstance(runs, dict) else runs
good = sum(r['conclusion'] == 'success' for r in runs)
check('numbers', good == len(runs), f'{len(runs) - good} check runs did not succeed')
says('report', f"had {pr['commits']} commits and changed {pr['changed_files']} files, with {pr['additions']:,} additions and {pr['deletions']} deletions")
says('report', f"{pr['commits']} commits, {pr['changed_files']} files, {pr['additions']:,} additions and {pr['deletions']} deletions, {good} successful checks")
for state in (pr, recheck):
    check('history', state['state'] == 'open' and not state['merged'] and state['head']['sha'].startswith('7e62194e0'), 'the pull request state differs from the text')
for label in ('DO NOT MERGE', 'breaking change'):
    check('history', label in {x['name'] for x in recheck['labels']}, f'label {label!r} is not in the last status')

# Numbers: after the review, recounted from the raw results.
POST, late, newest = 'bd0fe74d3', raw / 'post-review-2026-12-23', raw / 'new-head-2026-12-23'
head, status = raw / 'head-fc90becff-2026-12-23', raw / 'status-2026-12-24'
submitted = raw / 'head-cbd1deb0a-2026-12-25'
post = load('results/raw/post-review/correctness/cases.json')['results']
macro = lambda name: {'v2.0.0': r'\ms{v2.0.0}', POST: rf'\sha{{{POST}}}', 'v2.0.0-allfixes': r'\code{v2.0.0-allfixes}'}.get(name, name)
for variant in post[0]['results']:
    found = {c['id']: outcome(c['expect'] > 0, len(c['results'][variant]['typed']) > 0) for c in post
             if c['expect'] != 'ambiguous' and not isinstance(c['results'][variant]['typed'], str)}
    n = collections.Counter(found.values())
    p, r = n['TP'] / (n['TP'] + n['FP']), n['TP'] / (n['TP'] + n['FN'])
    missed = [k for k, v in found.items() if v == 'FN']
    says('report', f"{macro(variant)} & {n['TP']} & {n['FP']} & {n['TN']} & {n['FN']} & {p:.3f} & {r:.3f} & {' '.join(missed) if variant != 'baseline' else f'{len(missed)} cases'}")
    if variant == POST:
        rp, pp = r, p
for where in ('report', 'ABSTRACT'):
    says(where, f'recall on the suite increases to {rp:.3f} at a precision of {pp:.3f}')

review = [x for x in load('results/raw/post-review/review/review-symptoms.json')['results'] if x['variant'] != 'tsc']
old = {(x['id'], x['variant']): x['outcome'] for x in load('results/raw/review/review-symptoms.json')['results']}
bad = collections.defaultdict(list)
for x in review:
    if (x['outcome'] == 'stack overflow') if x['expect'] == 'terminates' else (x['outcome'] != x['expect']):
        bad[x['variant']].append(x['id'])
    check('numbers', x['variant'] == POST or old[x['id'], x['variant']] == x['outcome'], f"{x['id']}, {x['variant']}: differs from release 1.0.0")
overflows = [x['id'] for x in review if x['outcome'] == 'stack overflow']
check('numbers', (len({x['id'] for x in review}), bad['baseline'], bad['v2.0.0'], bad[POST], overflows)
      == (15, ['R1c', 'R2a', 'R2b', 'R3e'], ['R1a', 'R1b', 'R2a', 'R3a', 'R3c', 'R4a', 'R5a'], [], ['R5a']), 'review cases differ from the text of Section 14.5')
says('report', r'\textbf{seven} cases do not have the expected result. Six are wrong decisions (R1a, R1b, R2a, R3a, R3c and R4a). The seventh, R5a,')

units, reported, uses = 0, 0, 0
for corpus in ('sources', 'libs', 'packages', 'tests'):
    data = load(f'results/raw/post-review/realworld/{corpus}.json')
    for unit in data['units']:
        check('numbers', unit['results'][POST] == unit['results']['v2.0.0'], f"{corpus}, {unit['name']}: {POST} differs from v2.0.0")
    if corpus != 'tests':
        reported += data['summary'][POST]['reportsOnVoidTypeArgumentsAndDefaults']
        uses += data['occurrences']
check('numbers', (reported, uses) == (must, total), f'{POST} reports {reported} of {uses} uses')
usage = load('results/raw/post-review/budget/usage.json')
for name, label in (('suite', 'suite, 97 cases'), ('sources', r'corpus \code{sources}'), ('libs', r'corpus \code{libs}'), ('packages', r'corpus \code{packages}'),
                    ('tests', "the rule's own tests"), ('probes', r'probes (\autoref{sec:probes})')):
    u = usage[name]
    says('report', f"{label} & {u['analyses']} & {u['functionFields']} & {u['inferredReturnTypes']} & {u['expandedTypes']} & {u['mostPerDeclaration']}")

wrong = [p['id'] for p in load('results/raw/post-review/review/probes.json')['results'] if p['outcomes'][POST] != p['expect']]
check('numbers', wrong == ['P3', 'P6', 'P7', 'P8', 'P9', 'P12'], f'wrong probes: {wrong}')
says('report', r'\sha{bd0fe74d3} decides six of the 12 wrongly')
for run in load('results/raw/post-review/budget/boundary.json')['runs']:
    for x in run['results']:
        budget = run['budget']
        expected = ('stack overflow' if budget is None else 'accept') if x['shape'] == 'endless' else 'accept' if budget and x['n'] > budget else 'report'
        check('numbers', x['outcome'] == expected, f"budget {budget}, {x['shape']}, {x['n']}: {x['outcome']}")
        if x['shape'] == 'endless' and budget:
            check('numbers', x['counters']['expandedTypes'] == budget * x['n'], f"budget {budget}, {x['n']} declarations: {x['counters']['expandedTypes']} types")
designs = load('results/raw/post-review/budget/designs.json')['results']
check('numbers', len(designs) == 14 and all(d['outcomes'][POST] == 'report' if d['expect'] == 'report' else d['outcomes'][POST] != 'stack overflow' for d in designs), 'designs')

matrix = list(csv.DictReader((root / 'evidence/implementation/author-checks/regression-matrix.csv').open()))
for i, letter in enumerate('ABCDE', 1):
    rows = [r for r in matrix if r['finding'] == letter]
    fail = sum(r['published 7e62194'] != 'passed' for r in rows)
    says('report', f"RV{i} & {len(rows)} & {fail} & {4 if letter == 'E' else 0} & {sum(r['classic 6.0.3'] != 'passed' for r in rows)}")
says('report', f"Total & {len(matrix)} & {sum(r['published 7e62194'] != 'passed' for r in matrix)} & 4 & 0")

# Numbers: the later revisions, recounted from the raw results.
LATER = ('v2.0.0', POST, 'fc90becff', 'fc90becff-shared', 'fc90becff-selective')
SUB = 'results/raw/subsequent-revisions'
last_cases = load(f'{SUB}/correctness/cases.json')['results']
for variant in LATER:
    n = collections.Counter(outcome(c['expect'] > 0, len(c['results'][variant]['typed']) > 0) for c in last_cases if c['expect'] != 'ambiguous')
    suite_row({'v2.0.0': 'v2.0.0', 'fc90becff-shared': 'four limit variants', 'fc90becff-selective': 'four limit variants'}.get(variant, f'`{variant}`'), n)
wrong_by = {variant: {} for variant in LATER}
symptoms = [x for x in load(f'{SUB}/review/review-symptoms.json')['results'] if x['variant'] != 'tsc']
for variant in LATER:
    wrong_by[variant]['review'] = sum((x['outcome'] == 'stack overflow') if x['expect'] == 'terminates' else (x['outcome'] != x['expect']) for x in symptoms if x['variant'] == variant)
    wrong_by[variant]['probes'] = sum(p['outcomes'][variant] != p['expect'] for p in load(f'{SUB}/review/probes.json')['results'])
    for name in ('fields', 'finite', 'endless', 'many-fields'):
        rows = [c for c in load(f'{SUB}/cases.json')['results'] if c['set'] == name]
        wrong_by[variant][name] = sum(c['outcomes'][variant] not in ('report', 'accept') if c['expect'] == 'ends' else c['outcomes'][variant] != c['expect'] for c in rows)
for name, label, unit in (('review', '15 cases made from the review', ''), ('probes', '12 probes of the corrections', ''), ('fields', '36 class fields', ' false'),
                          ('finite', '17 finite inferred types', ' missed'), ('endless', '10 endless inferred types', ' no end'), ('many-fields', '8 classes with many fields', ' missed')):
    counts = [wrong_by[v][name] for v in LATER]
    says('README', f'| {label} | ' + ' | '.join(f'{c}{unit if c else ""}' for c in counts) + ' |')
for corpus in ('sources', 'libs', 'packages', 'tests'):
    for unit in load(f'{SUB}/realworld/{corpus}.json')['units']:
        check('numbers', all(unit['results'][v] == unit['results']['v2.0.0'] for v in LATER), f"{corpus}, {unit['name']}: a later build differs from v2.0.0")

# Numbers: classes with many members, recounted from the raw results.
MANY = 'results/raw/many-members'
COMPARED = ('bd0fe74d3', 'fc90becff', 'fc90becff-shared', 'fc90becff-selective', 'fc90becff-member')
ALL_LATER = (*COMPARED, 'fc90becff-member-selective')
for c, old_case in zip(load(f'{MANY}/candidate/correctness/cases.json')['results'], last_cases):
    check('numbers', all(c['results'][v] == old_case['results'][v] for v in ('bd0fe74d3', 'fc90becff')), f"{c['id']}: a control differs from the record")
    check('numbers', all(c['results'][v] == c['results']['fc90becff'] for v in ('fc90becff-member', 'fc90becff-member-selective')), f"{c['id']}: a member limit differs from fc90becff")
decided_programs = load(f'{MANY}/decisions.json')['results']


def report_row(label, values):
    says('report', f"{label} & {' & '.join(map(str, values))}\\\\")


def errors(kind, expect, wrong, variant):
    return sum(p['expect'] == expect and wrong in p['outcomes'][variant] for p in decided_programs if p['set'] == kind)


for kind in ('boundary', 'total'):
    n = sum(p['set'] == kind for p in decided_programs)
    report_row(f'{n} boundary programs, missed' if kind == 'boundary' else f'{n} classes around 5,000 types, missed', [errors(kind, 'report', 'accept', v) for v in ALL_LATER])
report_row('the same, false', [errors('boundary', 'accept', 'report', v) for v in ALL_LATER])
report_row(f"{sum(p['set'] == 'adversarial' and p['expect'] == 'report' for p in decided_programs)} finite adversarial programs, missed", [errors('adversarial', 'report', 'accept', v) for v in ALL_LATER])
report_row(f"{sum(p['set'] == 'adversarial' and p['expect'] == 'accept' for p in decided_programs)} valid adversarial programs, false", [errors('adversarial', 'accept', 'report', v) for v in ALL_LATER])
report_row(f"{sum(p['set'] == 'shared' for p in decided_programs)} classes whose members have one type, missed", [errors('shared', 'report', 'accept', v) for v in ALL_LATER])
report_row(f"{sum(p['set'] == 'order' for p in decided_programs)} programs in two orders, missed", [errors('order', 'report', 'accept', v) for v in ALL_LATER])
report_row('the same, false', [errors('order', 'accept', 'report', v) for v in ALL_LATER])
seeds = [load(f'{MANY}/random-{seed}.json') for seed in range(1, 7)]
for label, key in ((f"{sum(x['classes'] for x in seeds):,}".replace(',', '{,}') + ' random classes, missed', 'missed'), ('the same, false', 'falseReports')):
    report_row(label, [sum(x[key][v] for x in seeds) for v in ALL_LATER])


rerun = re.search(r'\ntime of the rerun: ([\d.]+) to ([\d.]+) of the record', (root / 'evidence/validation/1.2.0/many-members/rerun-cost.txt').read_text())
says('report', f'gave {rerun[1]} to {rerun[2]} times the times of the table')


def shown(value, form):
    if form == 's':
        return f'{value / 1000:.1f}' if value >= 1000 else f'{value / 1000:.2f}'
    return format(value, form)


def tex(number):
    return number.replace(',', '{,}')


def measured(kind, program, variant, key):
    found = [run for f in sorted((root / MANY).glob(f'{kind}*.json')) for p in json.loads(f.read_text())['results'] if p['id'] == program for run in p['runs']]
    base = statistics.median(run['instructions'] for run in found if run['build'] == 'none')
    values = [(run['instructions'] - base) / 1e9 if key == 'instructions' else run[key] for run in found if run['build'] == variant]
    return statistics.median(values)


for label, kind, key, form in (('Processor instructions, billions', 'cost', 'instructions', '.1f'), ('Types created by the checker', 'cost', 'types', ',.0f'), ('Elapsed time, s', 'cost', 'elapsedMs', 's'), ('Heap growth, MB', 'memory', 'peakHeapGrowthMb', ',.0f')):
    says('README', f'| {label} | ' + ' | '.join(shown(measured(kind, 'A19', v, key), form) for v in COMPARED) + ' |')
for label, kind, key, form in (('types created, 100 fields, 100 declarations', 'cost', 'types', ',.0f'), ('billions of instructions, the same', 'cost', 'instructions', '.1f'), ('heap growth in MB, the same', 'memory', 'peakHeapGrowthMb', ',.0f')):
    report_row(label, [tex(shown(measured(kind, 'A19', v, key), form)) for v in ALL_LATER])
for program, label in (('A14', '10 fields $\\times$ 100'), ('A20', '100 methods $\\times$ 100'), ('S4', '1,000 members'), ('O2', '300 classes, inferred members')):
    instructions = ' & '.join(shown(measured('cost', program, v, 'instructions'), '.1f') for v in COMPARED)
    says('report', f'{label} & {instructions} & ')
SHORT = {'E5': 'one declaration, 26 branches', 'E7': 'ring of 160 declarations', 'E8': 'doubling chain of 40 declarations', 'E10': '100 classes'}
for c in load(f'{SUB}/cost-idle.json')['results']:
    if c['id'] in SHORT:
        says('report', f"{c['id']}: {SHORT[c['id']]} & " + ' & '.join(f'{statistics.median(c[k][v]):,.1f}' for k in ('ms', 'heapGrowthMb') for v in COMPARED) + '\\\\')
trees = load(f'{MANY}/real-class-types.json')['results']
says('report', f"Of {sum(t['typeParameters'] for t in trees):,}".replace(',', '{,}') + f" type parameters, {sum(t['withInferredTypes'] for t in trees)} have")
says('report', f"None needs more than {max(t['mostTypesOfOneDeclaration'] for t in trees)} types from one declaration, for at most {max(t['mostInferredMembers'] for t in trees)} members")
for backend, passed_tests, skipped in (('classic', 458, 0), ('tsgo', 454, 4), ('tsrs', 454, 4)):
    b = json.loads(next((root / SUB / 'backends').glob(f'fc90becff*-{backend}-1.json')).read_text())
    check('numbers', (b['numPassedTests'], b['numFailedTests'], b['numPendingTests']) == (passed_tests, 0, skipped), f'{backend}: tests at fc90becff')

# Numbers: the checks of the pull request at each observation.
for observed, sha, path in (('2026-12-20 09:21:13', '7e62194e0', raw / 'pr-13433-check-runs.json'), ('2026-12-23 05:18:53', '7e62194e0', late / 'check-runs-7e62194e0.json'),
                            ('2026-12-23 05:18:53', POST, late / f'check-runs-{POST}.json'), ('2026-12-23 07:33:04', 'e7d9df92c', newest / 'check-runs-e7d9df92c.json'),
                            ('2026-12-23 10:12:38', 'fc90becff', head / 'check-runs-fc90becff.json'), ('2026-12-24 06:04:11', 'fc90becff', status / 'check-runs-fc90becff.json'),
                            ('2026-12-25 08:54:56', 'cbd1deb0a', submitted / 'check-runs-cbd1deb0a.json')):
    c = json.loads(path.read_text())
    n = collections.Counter(x['conclusion'] for x in c['check_runs'])
    check('numbers', c['total_count'] == len(c['check_runs']) and all(x['head_sha'].startswith(sha) for x in c['check_runs']), f'{path.name}: incomplete or another commit')
    says('report', f"{observed} & \\sha{{{sha}}} & {len(c['check_runs'])} & " + ', '.join(f'{n[k]} {k}' for k in ('success', 'failure', 'skipped') if n[k]))
failed = [x['name'] for x in json.loads((late / f'check-runs-{POST}.json').read_text())['check_runs'] if x['conclusion'] != 'success']
check('numbers', failed == ['Validate Breaking Change PR'], f'failed checks: {failed}')
for path in (late / 'run-51253326205-jobs.json', newest / 'run-51275532839-jobs.json', head / 'run-51301425212-jobs.json', submitted / 'run-51758197360-jobs.json'):
    jobs = json.loads(path.read_text())['jobs']
    check('numbers', len(jobs) == 29 and all(x['conclusion'] == 'success' for x in jobs), f'{path.name}: not 29 successful jobs')
says('report', 'all 29 of its jobs succeeded')
updated, last = json.loads((late / 'pull.json').read_text()), json.loads((newest / 'pull.json').read_text())
says('report', f"had {updated['commits']} commits and changed {updated['changed_files']} files, with {updated['additions']:,} additions and {updated['deletions']} deletions")
says('report', f"with {last['commits']} commits")
totals = load('results/summaries/post-review-ci.json')['test_totals']
for part, says_passed, count in (('ubuntu-latest, 24, eslint-plugin', 'passed {} tests of the plugin and skipped {}', 4), ('eslint-plugin, tsgo', 'passed {} and skipped {}', 4),
                                 ('oldest TypeScript', 'passed {} and skipped {}', 2)):
    x = [y for k, v in totals.items() if part in k for y in v]
    check('numbers', len(x) == count and not any(y['failed'] for y in x), f'{part}: {len(x)} jobs or failures')
    says('report', says_passed.format(f"{sum(y['passed'] for y in x):,}", sum(y['skipped'] for y in x)))
for path, sha, resolved in ((late, POST, False), (newest, 'e7d9df92c', False), (head, 'fc90becff', False), (status, 'fc90becff', True), (submitted, 'cbd1deb0a', True)):
    state, t = json.loads((path / 'pull.json').read_text()), json.loads((path / 'threads.json').read_text())['data']['repository']['pullRequest']
    check('history', state['state'] == 'open' and not state['merged'] and state['head']['sha'].startswith(sha), f'{path.name}: state differs from the text')
    check('history', t['reviewDecision'] == 'REVIEW_REQUIRED' and [x['isResolved'] for x in t['reviewThreads']['nodes']] == [resolved] * 4, f'{path.name}: review state')
    check('history', {'DO NOT MERGE', 'breaking change'} <= {x['name'] for x in state['labels']}, f'{path.name}: labels')
says('report', 'at 07:33:04 UTC')
says('README', submitted.joinpath('observed-at.txt').read_text().strip())
says('report', '2026-12-24 at 06:04:11 UTC')
says('report', '2026-12-25 at 08:54:56 UTC')
state = json.loads((submitted / 'pull.json').read_text())
says('report', f"with {state['commits']} commits, {state['changed_files']} changed files, {state['additions']:,} additions and {state['deletions']} deletions")
candidate = load('evidence/implementation/submitted-candidate.json')
public = json.loads((submitted / 'commit-cbd1deb0a.json').read_text())
check('history', (public['sha'], public['tree']['sha'], public['parents'][0]['sha']) == tuple(candidate['submitted'][k] for k in ('sha', 'tree', 'parent')), 'the submitted commit differs from the record')
check('history', all(candidate['submitted'][k] == candidate['experimental'][k] for k in ('tree', 'parent')) and candidate['experimental']['sha'].startswith('a30589dd9'), 'the experimental commit has another tree')
says('report', candidate['submitted']['tree'][:9])

# Numbers: the final comparison before the submission.
FINAL = 'results/raw/final-comparison'
BUILDS = ('fc90becff', 'a30589dd9', '3b4194e56')
final = list(csv.DictReader((root / FINAL / 'decisions.csv').open()))
for r in final:
    r.update({k: int(r[k]) for k in ('expected', *BUILDS) if r[k] != '?'})
judged = [r for r in final if r['expected'] != '?']
missed, false = ([sum((r[b] < r['expected']) if kind == 'missed' else (r[b] > r['expected']) for r in judged) for b in BUILDS] for kind in ('missed', 'false'))
check('numbers', all(len({r[b] for b in BUILDS}) == 1 for r in final if r['expected'] == '?'), 'final comparison: undecided programs')
report_row(f"{len(final)} programs, {sum(r['expected'] > 0 for r in judged)} of them to report, missed", missed)
report_row('the same, false', false)
check('numbers', len(final) - len(judged) == 35, 'final comparison: programs without a decision')
gained, lost = ([[r['id'] for r in judged if (r[b] == r['expected']) == better and r[b] != r['fc90becff']] for b in BUILDS[1:]] for better in (True, False))
says('report', f"reports that \\sha{{fc90becff}} misses, gained & -- & {len(gained[0])} & {len(gained[1])}")
says('report', f"reports that \\sha{{fc90becff}} makes, lost & -- & {len(lost[0])} & {len(lost[1])}")
check('numbers', lost[0] == lost[1] and sorted(lost[0]) == sorted(['T3', 'T4', 'T13', 'S5', 'S6', 'S7', 'OT3', 'OT4', 'OS3']), f'final comparison: lost {lost}')
check('numbers', sum(all(r[b] < r['expected'] for b in BUILDS) for r in judged) == 43 and set(gained[0]) <= set(gained[1]), 'final comparison: missed by all, or gained')
classes = list(csv.DictReader((root / FINAL / 'random-classes.csv').open()))
report_row(f"{len(classes):,}".replace(',', '{,}') + f" random classes, {sum(int(r['without limits']) > 0 for r in classes)} of them to report, missed", [sum(int(r[b]) < int(r['without limits']) for r in classes) for b in BUILDS])
check('numbers', not any(int(r[b]) > int(r['without limits']) for r in classes for b in BUILDS), 'final comparison: a false report on a random class')
later = load('evidence/implementation/later-commits.json')
check('history', all(o['identical'] == (o['bd0fe74d3'] == o['e7d9df92c']) for o in later['objects'])
      and all(o['identical'] for o in later['objects'] if 'eslint-plugin/src' in o['path'] or '/tests/' in o['path']), 'the rule changed after bd0fe74d3')

# History: milestones and the timeline of the report.
milestones = load('evidence/implementation/milestones.json')
parent = milestones['baseline']['sha']
commits = load('evidence/github/raw/pr-13433-commits.json')
check('history', len(milestones['milestones']) == len(commits), 'the pull request did not have one commit per milestone')
for m, c in zip(milestones['milestones'], commits):
    check('history', m['parent'] == parent and [p['sha'] for p in c['parents']] == [parent] and m['sha'] == c['sha'], f"{m['tag']} is not based on {parent[:9]}")
    parent = m['sha']
item = lambda n: load(f'evidence/github/raw/{n}.json')
EVENTS = {
    '2015-08-10': item('typescript/issue-4260')['created_at'], '2018-10-19': item('typescript/pr-27522')['merged_at'],
    '2018-03-27': item('typescript/release-v2.8.1')['published_at'], '2018-11-29': item('typescript/release-v3.2.1')['published_at'],
    '2018-12-23': item('typescript/issue-29131')['created_at'], '2019-01-26': item('issue-146')['created_at'],
    '2020-04-26': item('pr-1847')['merged_at'], '2021-07-06': item('issue-3612')['created_at'], '2022-01-12': item('issue-4436')['created_at'],
    '2023-02-23': item('issue-5384')['closed_at'], '2023-02-28': item('issue-6547')['created_at'], '2023-07-14': item('issue-7227')['created_at'],
    '2023-12-22': item('issue-8113')['created_at'], '2026-11-21': item('pr-13228')['created_at'], '2026-12-20': pr['created_at'],
    '2026-12-25': json.loads((submitted / 'run-51758197360.json').read_text())['created_at'], '2026-12-17': milestones['baseline']['commitDate'], '2026-12-19': milestones['milestones'][-1]['commitDate'],
}
timeline = flat((root / 'report/latex/sections/G-history.tex').read_text())
EVENTS['2026-12-21'] = next(e['created_at'] for e in item('status-recheck/pr-13433-timeline') if e.get('event') == 'labeled' and e['label']['name'] == 'breaking change')
EVENTS['2026-12-23'] = load('evidence/implementation/post-review-commits.json')['pushed']['at']
for date, evidence in EVENTS.items():
    check('history', evidence.startswith(date) and f'{date} &' in timeline, f'timeline date {date}, evidence {evidence}')

# Commits named in the text.
known = ' '.join(p.read_text(errors='replace') for p in [root / 'evidence/baseline/rule-history.txt', root / 'evidence/implementation/milestones.json',
                                                         root / 'evidence/implementation/post-review-commits.json', root / 'evidence/implementation/local-variants.json', newest / 'commits.json', head / 'commits.json', submitted / 'commits.json', submitted / 'codecov.json',
                                                         root / SUB / 'backends/provenance.txt',
                                                         raw / 'pr-13433.json', raw / 'pr-13433-commits.json', *raw.glob('typescript/*.json')])
known += (root / 'report/latex/technicalReport.tex').read_text()[:600]
for path in [p for p in files if p.suffix in ('.md', '.tex', '.sh') and 'evidence' not in p.parts]:
    text = path.read_text()
    for sha in set(re.findall(r'(?<![\w-])(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{9}(?:[0-9a-f]{31})?(?![\w-])', text)):
        check('commits', sha in known, f'{path.relative_to(root)}: {sha} is not in the evidence')

# Links and anchors, also in the HTML of the README headers.
markdown = {p: re.sub(r'```.*?```', '', p.read_text(), flags=re.S) for p in files if p.suffix == '.md' and 'raw' not in p.parts}
anchors = {p: set(re.findall(r'<a id="([^"]+)"', text)) for p, text in markdown.items()}
for path, text in markdown.items():
    text = re.sub(r'`[^`\n]*`', '', text)
    for target in re.findall(r'\]\(([^)\s]+)\)', text) + re.findall(r'(?:href|src)="([^"]+)"', text):
        if not re.match(r'\w+:', target):
            name, _, anchor = target.partition('#')
            linked = (path.parent / name).resolve() if name else path
            check('links', linked.exists() and (not anchor or anchor in anchors.get(linked, ())), f'{path.relative_to(root)}: {target}')

# Languages. The wording of the translations is not checked.
LANGUAGES = ('zh-CN', 'zh-TW')


def arguments(macro, text):
    found = []
    for m in re.finditer(r'\\' + macro + r'\*?(?:\[[^\]]*\])?\{', text):
        i, depth = m.end(), 1
        while depth:
            depth += {'{': 1, '}': -1}.get(text[i], 0) if text[i - 1] != '\\' else 0
            i += 1
        found.append(re.sub(r'\s+', ' ', text[m.end():i - 1]))
    return found


def latex_facts(text):
    count = collections.Counter
    facts = {'code': re.findall(r'\\begin\{lstlisting\}(?:\[[^\n]*\])?\n(.*?)\\end\{lstlisting\}', text, re.S)}
    text = re.sub(r'(?<!\\)%.*', '', re.sub(r'\\begin\{lstlisting\}.*?\\end\{lstlisting\}', '', text, flags=re.S))
    facts |= {'labels': arguments('label', text), 'headings': re.findall(r'\\((?:sub)*section)\*?\{', text), 'environments': count(re.findall(r'\\begin\{(\w+\*?)\}', text))}
    facts['references'] = count(x for a in arguments('(?:autoref|ref|eqref|nameref)', text) for x in a.split(','))
    facts['citations'] = count(x.strip() for a in arguments('cite', text) for x in a.split(','))
    for macro in ('code', 'file', 'sha', 'ms', 'issue', 'pr', 'input', 'includegraphics'):
        facts[macro] = count(arguments(macro, text))
    rows = [row for table in re.findall(r'\\begin\{(?:tabular|longtable)\}.*?\\end\{(?:tabular|longtable)\}', text, re.S) for row in table.split('\\\\')]
    facts['table rows'] = len(rows)
    facts['table values'] = count(re.findall(r'\d+(?:[.,]\d+)*', re.sub(r'\\(?:begin|cmidrule)[^\n]*|[LRC]\{[\d.]+\}|\\\w+\{?', '', ' '.join(rows))))
    return facts


def readme_facts(text):
    text = re.sub(r'zh-(?:CN|TW)|December \d+, 2026|2026 年 12 月 \d+ 日', '', text)
    code = [re.sub(r'//.*', '', block) for block in re.findall(r'```.*?```', text, re.S)]
    prose = re.sub(r'```.*?```', '', text, flags=re.S)
    return {'code': [re.sub(r' +\n', '\n', c) for c in code], 'headings': re.findall(r'^#+', prose, re.M), 'anchors': re.findall(r'<a id="([^"]+)"', prose),
            'table rows': len(re.findall(r'^\|', prose, re.M)), 'list items': len(re.findall(r'^- ', prose, re.M)), 'values': collections.Counter(re.findall(r'\d+(?:[.,]\d+)*', prose))}


def same(name, original, translation):
    for key in original:
        check('languages', original[key] == translation[key], f'{name}: {key}')


for language in LANGUAGES:
    for folder in ('sections', 'generated'):
        original, translation = root / 'report/latex' / folder, root / 'report/latex' / language / folder
        check('languages', {p.name for p in original.glob('*.tex')} == {p.name for p in translation.glob('*.tex')}, f'{language}/{folder}: other files')
        for path in sorted(translation.glob('*.tex')):
            same(f'{language}/{folder}/{path.name}', latex_facts((original / path.name).read_text()), latex_facts(path.read_text()))
    same(f'README.{language}.md', readme_facts((root / 'README.md').read_text()), readme_facts((root / f'README.{language}.md').read_text()))
    editions = [root / 'report/technical-report.md', root / f'report/technical-report.{language}.md']
    check('languages', [re.findall(r'<a id="([^"]+)"', p.read_text()) if p.exists() else None for p in editions][::-1] == [re.findall(r'<a id="([^"]+)"', editions[0].read_text())] * 2,
          f'technical-report.{language}.md: anchors')
    check('languages', (root / f'report/technical-report.{language}.pdf').exists(), f'technical-report.{language}.pdf is missing')

# Private data. Public commit metadata in evidence/ keeps GitHub's own addresses.
EMAIL = re.compile(r'(?<![\w.+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b')
SECRET = re.compile(r'gh[pousr]_\w{20,}|github_pat_\w+|-----BEGIN [A-Z ]*PRIVATE KEY|claude\.ai/code/session|\blocal_[0-9a-f]{8}-')
HOME = re.compile(r'/Users/(?!josh/project)\w+|/private/(?:tmp|var)|/var/folders|C:\\Users')
for path in files:
    if path.suffix in ('.png', '.pdf') or path == pathlib.Path(__file__).resolve():
        continue
    text = (gzip.open(path, 'rt', errors='replace').read() if path.suffix == '.gz' else path.read_text(errors='replace'))
    name = path.relative_to(root)
    mails = {m for m in EMAIL.findall(text) if not m.endswith('noreply.github.com') and not m.endswith('.sty') and m not in ('noreply@github.com', 'git@github.com')}
    check('private', not mails, f'{name}: {len(mails)} e-mail address(es)')
    check('private', not SECRET.search(text), f'{name}: token or session link')
    check('private', path.suffix == '.gz' or not HOME.search(text), f'{name}: home or temporary directory')

# Citation file.
cff = (root / 'CITATION.cff').read_text()
top = dict(re.findall(r'^([\w-]+): *(.*)$', cff, re.M))
for key in ('cff-version', 'message', 'title', 'authors'):
    check('citation', key in top, f'{key} is missing')
check('citation', top.get('cff-version') == '1.2.0' and top.get('type') in ('software', 'dataset'), 'version or type')
check('citation', re.fullmatch(r'"\d{4}-\d\d-\d\d"', top.get('date-released', '')), 'date-released')
check('citation', f"## {top['version']} ({top['date-released'][1:-1]})" in (root / 'CHANGELOG.md').read_text(), 'version or date differs from CHANGELOG.md')

# Checksums.
sums = root / 'SHA256SUMS'
digests = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files if p != sums}
if '--write-checksums' in sys.argv:
    sums.write_text(''.join(f'{d}  {n}\n' for n, d in digests.items()))
recorded = dict(reversed(line.split('  ', 1)) for line in sums.read_text().splitlines()) if sums.exists() else {}
for name in sorted(digests.keys() | recorded.keys()):
    check('checksums', digests.get(name) == recorded.get(name), f'{name} is ' + ('not listed' if name not in recorded else 'missing' if name not in digests else 'different'))

for group in ('numbers', 'history', 'commits', 'languages', 'links', 'private', 'citation', 'checksums'):
    bad = [f for f in failures if f.startswith(group + ':')]
    print(f"{group:10} {passed[group]:5} passed, {len(bad)} failed")
    for f in bad[:20]:
        print('  ' + f[len(group) + 2:])
sys.exit(bool(failures))
