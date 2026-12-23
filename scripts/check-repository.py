#!/usr/bin/env python3
"""Checks the repository: numbers, history, links, private data, checksums.

  numbers    recomputes the main figures from results/ and evidence/ and looks
             for them in the text of the report, README and abstract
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
sections = {p.stem: flat(p.read_text()) for p in (root / 'report/latex/sections').glob('*.tex')}
readme, abstract = flat((root / 'README.md').read_text()), flat((root / 'ABSTRACT.md').read_text())


def says(where, text):
    source = {'README': readme, 'ABSTRACT': abstract}.get(where) or next(v for k, v in sections.items() if k.startswith(where))
    check('numbers', text in source, f'{where} does not contain {text!r}')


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
for where in ('01', 'ABSTRACT'):
    says(where, f'suite of {len(cases)} cases, {len(decided)} of them decided')
    says(where, f'precision rises from {p0:.3f} to {p2:.3f} and recall from {r0:.3f} to {r2:.3f}')
    says(where, f"judges {({10: 'ten'})[len(variants)]} builds")
says('README', f'({len(cases)} cases, {len(decided)} decided): precision | {p0:.3f} | {p2:.3f} |')
says('README', f'recall | {r0:.3f} | {r2:.3f} |')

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
says('README', f'the {must} that must be reported | {real["baseline"]["TP"]} found | {must} found |')
says('README', f'false reports | {real["baseline"]["FP"]} | {real["v2.0.0"]["FP"]} |')

# Numbers: times.
bench = {(r['suite'], r['scenario'], r['spec']): r for r in csv.DictReader((root / 'results/processed/benchmarks.csv').open())}


def cold(suite, scenario, spec):
    return float(bench[suite, scenario, spec]['cold_median_ms'])


for label, key in (('without `void` type arguments', ('synthetic', 'no-void')), ('1,000 calls with `void` type arguments', ('synthetic', 'calls')),
                   ('248 source files of typescript-eslint', ('realistic', 'eslint-plugin-src-248-files'))):
    says('README', f"{label} | {cold(*key, 'baseline'):.1f} ms | {cold(*key, 'v2.0.0'):.1f} ms |")
before, after = (cold('synthetic', 'cross-file-forwarding', v) for v in ('v1.2.0', 'v1.3.0'))
says('ABSTRACT', f'from {round(before, -1):.0f} to {after:.0f} ms')
scenarios = {s for suite, s, _ in bench if suite == 'synthetic'}
overhead = max(cold('synthetic', s, 'v2.0.0') - cold('synthetic', s, 'baseline') for s in scenarios)
says('ABSTRACT', f'up to {round(overhead, -1):.0f} ms')

# Numbers: pull request and CI.
pr, recheck = load('evidence/github/raw/pr-13433.json'), load('evidence/github/raw/status-recheck/pr-13433.json')
runs = load('evidence/github/raw/pr-13433-check-runs.json')
runs = runs['check_runs'] if isinstance(runs, dict) else runs
good = sum(r['conclusion'] == 'success' for r in runs)
check('numbers', good == len(runs), f'{len(runs) - good} check runs did not succeed')
says('13', f"had {pr['commits']} commits and changed {pr['changed_files']} files, with {pr['additions']:,} additions and {pr['deletions']} deletions")
says('13', f"{pr['commits']} commits, {pr['changed_files']} files, {pr['additions']:,} additions and {pr['deletions']} deletions, {good} successful checks")
for state in (pr, recheck):
    check('history', state['state'] == 'open' and not state['merged'] and state['head']['sha'].startswith('7e62194e0'), 'the pull request state differs from the text')
for label in ('DO NOT MERGE', 'breaking change'):
    check('history', label in {x['name'] for x in recheck['labels']}, f'label {label!r} is not in the last status')

# Numbers: after the review (Section 14), recounted from the raw results.
POST, late, newest = 'bd0fe74d3', raw / 'post-review-2026-12-23', raw / 'new-head-2026-12-23'
post = load('results/raw/post-review/correctness/cases.json')['results']
macro = lambda name: {'v2.0.0': r'\ms{v2.0.0}', POST: rf'\sha{{{POST}}}', 'v2.0.0-allfixes': r'\code{v2.0.0-allfixes}'}.get(name, name)
for variant in post[0]['results']:
    found = {c['id']: outcome(c['expect'] > 0, len(c['results'][variant]['typed']) > 0) for c in post
             if c['expect'] != 'ambiguous' and not isinstance(c['results'][variant]['typed'], str)}
    n = collections.Counter(found.values())
    p, r = n['TP'] / (n['TP'] + n['FP']), n['TP'] / (n['TP'] + n['FN'])
    missed = [k for k, v in found.items() if v == 'FN']
    says('14', f"{macro(variant)} & {n['TP']} & {n['FP']} & {n['TN']} & {n['FN']} & {p:.3f} & {r:.3f} & {' '.join(missed) if variant != 'baseline' else f'{len(missed)} cases'}")
    if variant == POST:
        rp, pp = r, p
says('README', f'precision | {p0:.3f} | {p2:.3f} | {pp:.3f} |')
says('README', f'recall | {r0:.3f} | {r2:.3f} | {rp:.3f} |')
for where in ('01', 'ABSTRACT'):
    says(where, f'Recall on the suite rises from {r2:.3f} to {rp:.3f} with precision still at {pp:.3f}')
for where in ('14', '16'):
    says(where, f'{rp:.3f}')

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
says('README', f"not as expected | {len(bad['baseline'])} | {len(bad['v2.0.0'])} | {len(bad[POST])} |")
says('14', r'\textbf{seven} cases do not have the expected result. Six are wrong decisions (R1a, R1b, R2a, R3a, R3c and R4a). The seventh, R5a,')

units, reported, uses = 0, 0, 0
for corpus in ('sources', 'libs', 'packages', 'tests'):
    data = load(f'results/raw/post-review/realworld/{corpus}.json')
    for unit in data['units']:
        check('numbers', unit['results'][POST] == unit['results']['v2.0.0'], f"{corpus}, {unit['name']}: {POST} differs from v2.0.0")
    if corpus != 'tests':
        reported += data['summary'][POST]['reportsOnVoidTypeArgumentsAndDefaults']
        uses += data['occurrences']
check('numbers', (reported, uses) == (must, total), f'{POST} reports {reported} of {uses} uses')
says('README', f'must be reported | {real["baseline"]["TP"]} found | {must} found | {reported} found |')
usage = load('results/raw/post-review/budget/usage.json')
for name, label in (('suite', 'suite, 97 cases'), ('sources', r'corpus \code{sources}'), ('libs', r'corpus \code{libs}'), ('packages', r'corpus \code{packages}'),
                    ('tests', "the rule's own tests"), ('probes', r'probes (\autoref{sec:pr-remaining})')):
    u = usage[name]
    says('14', f"{label} & {u['analyses']} & {u['functionFields']} & {u['inferredReturnTypes']} & {u['expandedTypes']} & {u['mostPerDeclaration']}")

wrong = [p['id'] for p in load('results/raw/post-review/review/probes.json')['results'] if p['outcomes'][POST] != p['expect']]
check('numbers', wrong == ['P3', 'P6', 'P7', 'P8', 'P9', 'P12'], f'wrong probes: {wrong}')
says('14', r'\sha{bd0fe74d3} decides six of the 12 wrongly')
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
    says('14', f"RV{i} & {len(rows)} & {fail} & {4 if letter == 'E' else 0} & {sum(r['classic 6.0.3'] != 'passed' for r in rows)}")
says('14', f"Total & {len(matrix)} & {sum(r['published 7e62194'] != 'passed' for r in matrix)} & 4 & 0")

# Numbers: the checks of the pull request at each observation.
for observed, sha, path in (('2026-12-20 09:21:13', '7e62194e0', raw / 'pr-13433-check-runs.json'), ('2026-12-23 05:18:53', '7e62194e0', late / 'check-runs-7e62194e0.json'),
                            ('2026-12-23 05:18:53', POST, late / f'check-runs-{POST}.json'), ('2026-12-23 07:33:04', 'e7d9df92c', newest / 'check-runs-e7d9df92c.json')):
    c = json.loads(path.read_text())
    n = collections.Counter(x['conclusion'] for x in c['check_runs'])
    check('numbers', c['total_count'] == len(c['check_runs']) and all(x['head_sha'].startswith(sha) for x in c['check_runs']), f'{path.name}: incomplete or another commit')
    says('13', f"{observed} & \\sha{{{sha}}} & {len(c['check_runs'])} & " + ', '.join(f'{n[k]} {k}' for k in ('success', 'failure', 'skipped') if n[k]))
failed = [x['name'] for x in json.loads((late / f'check-runs-{POST}.json').read_text())['check_runs'] if x['conclusion'] != 'success']
check('numbers', failed == ['Validate Breaking Change PR'], f'failed checks: {failed}')
for path in (late / 'run-51253326205-jobs.json', newest / 'run-51275532839-jobs.json'):
    jobs = json.loads(path.read_text())['jobs']
    check('numbers', len(jobs) == 29 and all(x['conclusion'] == 'success' for x in jobs), f'{path.name}: not 29 successful jobs')
says('13', 'all 29 of its jobs succeeded')
updated, last = json.loads((late / 'pull.json').read_text()), json.loads((newest / 'pull.json').read_text())
says('13', f"had {updated['commits']} commits and changed {updated['changed_files']} files, with {updated['additions']:,} additions and {updated['deletions']} deletions")
says('13', f"with {last['commits']} commits")
totals = load('results/summaries/post-review-ci.json')['test_totals']
for part, says_passed, count in (('ubuntu-latest, 24, eslint-plugin', 'passed {} tests of the plugin and skipped {}', 4), ('eslint-plugin, tsgo', 'passed {} and skipped {}', 4),
                                 ('oldest TypeScript', 'passed {} and skipped {}', 2)):
    x = [y for k, v in totals.items() if part in k for y in v]
    check('numbers', len(x) == count and not any(y['failed'] for y in x), f'{part}: {len(x)} jobs or failures')
    says('13', says_passed.format(f"{sum(y['passed'] for y in x):,}", sum(y['skipped'] for y in x)))
for path, sha in ((late, POST), (newest, 'e7d9df92c')):
    state, t = json.loads((path / 'pull.json').read_text()), json.loads((path / 'threads.json').read_text())['data']['repository']['pullRequest']
    check('history', state['state'] == 'open' and not state['merged'] and state['head']['sha'].startswith(sha), f'{path.name}: state differs from the text')
    check('history', t['reviewDecision'] == 'REVIEW_REQUIRED' and [x['isResolved'] for x in t['reviewThreads']['nodes']] == [False] * 4, f'{path.name}: review state')
    check('history', {'DO NOT MERGE', 'breaking change'} <= {x['name'] for x in state['labels']}, f'{path.name}: labels')
for where in ('README', '13'):
    says(where, {'README': (newest / 'observed-at.txt').read_text().strip(), '13': 'at 07:33:04 UTC'}[where])
later = load('evidence/implementation/later-commits.json')
check('history', all(o['identical'] == (o['bd0fe74d3'] == o['e7d9df92c']) for o in later['objects'])
      and all(o['identical'] for o in later['objects'] if 'eslint-plugin/src' in o['path'] or '/tests/' in o['path']), 'the rule changed after bd0fe74d3')

# History: milestones and the timeline of the report.
milestones = load('evidence/implementation/milestones.json')
parent = milestones['baseline']['sha']
commits = load('evidence/github/raw/pr-13433-commits.json')
for m, c in zip(milestones['milestones'], commits, strict=True):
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
    '2026-12-17': milestones['baseline']['commitDate'], '2026-12-19': milestones['milestones'][-1]['commitDate'],
}
timeline = next(v for k, v in sections.items() if k.startswith('03'))
EVENTS['2026-12-21'] = next(e['created_at'] for e in item('status-recheck/pr-13433-timeline') if e.get('event') == 'labeled' and e['label']['name'] == 'breaking change')
EVENTS['2026-12-23'] = load('evidence/implementation/post-review-commits.json')['pushed']['at']
for date, evidence in EVENTS.items():
    check('history', evidence.startswith(date) and f'{date} &' in timeline, f'timeline date {date}, evidence {evidence}')

# Commits named in the text.
known = ' '.join(p.read_text(errors='replace') for p in [root / 'evidence/baseline/rule-history.txt', root / 'evidence/implementation/milestones.json',
                                                         root / 'evidence/implementation/post-review-commits.json', newest / 'commits.json',
                                                         raw / 'pr-13433.json', raw / 'pr-13433-commits.json', *raw.glob('typescript/*.json')])
known += (root / 'report/latex/technicalReport.tex').read_text()[:600]
for path in [p for p in files if p.suffix in ('.md', '.tex', '.sh') and 'evidence' not in p.parts]:
    text = path.read_text()
    for sha in set(re.findall(r'(?<![\w-])(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{9}(?:[0-9a-f]{31})?(?![\w-])', text)):
        check('commits', sha in known, f'{path.relative_to(root)}: {sha} is not in the evidence')

# Links.
for path in [p for p in files if p.suffix == '.md' and 'raw' not in p.parts]:
    text = re.sub(r'```.*?```', '', path.read_text(), flags=re.S)
    anchors = set(re.findall(r'<a id="([^"]+)"', text))
    for target in re.findall(r'\]\(([^)\s]+)\)', re.sub(r'`[^`\n]*`', '', text)):
        if target.startswith('#'):
            check('links', target[1:] in anchors, f'{path.relative_to(root)}: {target}')
        elif not re.match(r'\w+:', target):
            check('links', (path.parent / target.split('#')[0]).exists(), f'{path.relative_to(root)}: {target}')

# Private data. Public commit metadata in evidence/ keeps GitHub's own addresses.
EMAIL = re.compile(r'(?<![\w.+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b')
SECRET = re.compile(r'gh[pousr]_\w{20,}|github_pat_\w+|-----BEGIN [A-Z ]*PRIVATE KEY|claude\.ai/code/session|\blocal_[0-9a-f]{8}-')
HOME = re.compile(r'/Users/(?!josh/project)\w+|/private/(?:tmp|var)|/var/folders|C:\\Users')
for path in files:
    if path.suffix in ('.png', '.pdf') or path == pathlib.Path(__file__).resolve():
        continue
    text = (gzip.open(path, 'rt', errors='replace').read() if path.suffix == '.gz' else path.read_text(errors='replace'))
    name = path.relative_to(root)
    mails = {m for m in EMAIL.findall(text) if not m.endswith('noreply.github.com') and m not in ('noreply@github.com', 'git@github.com')}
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

for group in ('numbers', 'history', 'commits', 'links', 'private', 'citation', 'checksums'):
    bad = [f for f in failures if f.startswith(group + ':')]
    print(f"{group:10} {passed[group]:5} passed, {len(bad)} failed")
    for f in bad[:20]:
        print('  ' + f[len(group) + 2:])
sys.exit(bool(failures))
