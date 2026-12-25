#!/usr/bin/env python3
"""Compares the deterministic results of a rerun with the recorded ones.

Durations, time limits, stack traces and the titles and notes of the cases are ignored; versions that differ are
listed. Of the benchmarks, only the search counters and the numbers of reports are compared, for the
scenarios and builds that both runs have. Missing files are reported, so a partial rerun can be
compared too. The source of the local experiments (fc90becff-shared, -selective, -member and
-member-selective, and the rejected designs, design-*) is not published; if the rerun lacks them,
their recorded results are left out of the comparison. (The source tree of -member was published
later as cbd1deb0a; REPRODUCIBILITY.md shows how to compare that build.) Of the cost of classes with many members,
the numbers of types and reports are compared.

Usage: compare-results.py <recorded results/raw> <rerun results/raw>
Exit status 1 if an outcome differs.
"""
import json
import pathlib
import sys

FILES = ['correctness/cases.json', 'correctness/tuple-rest.json', 'realworld/libs.json', 'realworld/packages.json', 'realworld/sources.json',
         'realworld/tests.json', 'realworld/witnesses.json', 'review/review-symptoms.json',
         *(f'post-review/{name}' for name in (
             'correctness/cases.json', 'correctness/tuple-rest.json', 'realworld/libs.json', 'realworld/packages.json', 'realworld/sources.json',
             'realworld/tests.json', 'review/review-symptoms.json', 'review/probes.json', 'budget/boundary.json', 'budget/designs.json', 'budget/usage.json')),
         *(f'subsequent-revisions/{name}' for name in (
             'correctness/cases.json', 'correctness/tuple-rest.json', 'realworld/libs.json', 'realworld/packages.json', 'realworld/sources.json',
             'realworld/tests.json', 'review/review-symptoms.json', 'review/probes.json', 'cases.json', 'depth.json')),
         *(f'many-members/{name}.json' for name in ('decisions', *(f'random-{seed}' for seed in range(1, 7)), 'real-class-types'))]
BENCHMARKS = ['synthetic', 'syntax', 'depth', 'graph', 'shared', 'files', 'options', 'realistic']
IGNORED = {'seconds', 'limitMs', 'title', 'note', 'environment', 'node', 'typescript', 'stderrHead', 'bottomFrames', 'frames'}


UNPUBLISHED = {'fc90becff-shared', 'fc90becff-selective', 'fc90becff-member', 'fc90becff-member-selective',
               *(f'design-{name}' for name in ('stop-at-unknown', 'member-without-total', 'field-members-only', 'member-total-as-sum', 'member-total-1000',
                                               'skip-endless-fields', 'skip-endless-fields-with-total', 'shared-visits', 'after-the-first', 'by-printed-type'))}


def without(value, builds):
    """The recorded data without the results of some builds."""
    if isinstance(value, dict):
        return {k: without(v, builds) for k, v in value.items() if k not in builds}
    if isinstance(value, list):
        return [without(v, builds) for v in value if not (v in builds if isinstance(v, str) else isinstance(v, dict) and v.get('variant') in builds)]
    return value


def leaves(value, path=''):
    if isinstance(value, dict):
        for key, child in value.items():
            if key not in IGNORED:
                yield from leaves(child, f'{path}/{key}')
    elif isinstance(value, list):
        yield f'{path}/length', len(value)
        for i, child in enumerate(value):
            yield from leaves(child, f'{path}/{i}')
    else:
        yield path, value


def versions(data):
    return {k: v for k, v in {**data.get('environment', {}), **{k: data[k] for k in ('node', 'typescript') if k in data}}.items()}


recorded, rerun = map(pathlib.Path, sys.argv[1:3])
failed = False
for name in FILES:
    if not (rerun / name).exists():
        print(f'{name}: not rerun')
        continue
    a, b = (json.loads((base / name).read_text()) for base in (recorded, rerun))
    missing = {v for v in UNPUBLISHED if f'"{v}"' in (recorded / name).read_text() and f'"{v}"' not in (rerun / name).read_text()}
    a = without(a, missing)
    x, y = dict(leaves(a)), dict(leaves(b))
    different = [k for k in sorted(x.keys() | y.keys()) if x.get(k) != y.get(k)]
    print(f'{name}: {len(x)} values, ' + (f'{len(different)} differ' if different else 'identical')
          + (f'; without {" and ".join(sorted(missing))}' if missing else ''))
    for key in different[:10]:
        print(f'  {key}: {x.get(key)!r} -> {y.get(key)!r}')
    if versions(a) != versions(b):
        print(f'  versions: {versions(a)} -> {versions(b)}')
    failed |= bool(different)
for suite in BENCHMARKS:
    name = f'benchmarks/{suite}.json'
    if not (rerun / name).exists():
        print(f'{name}: not rerun')
        continue
    a, b = ({r['name']: {f'{kind}/{k}': v for kind in ('counters', 'reports') for k, v in r[kind].items()} for r in json.loads((base / name).read_text())['results']}
            for base in (recorded, rerun))
    common = [(scenario, key) for scenario in a if scenario in b for key in a[scenario] if key in b[scenario]]
    different = [(s, k) for s, k in common if a[s][k] != b[s][k]]
    print(f'{name}: {len(a.keys() & b.keys())} of {len(a)} scenarios, {len(common)} counter sets and report counts, '
          + (f'{len(different)} differ' if different else 'identical'))
    for scenario, key in different[:10]:
        print(f'  {scenario}/{key}: {a[scenario][key]} -> {b[scenario][key]}')
    failed |= bool(different) or not common
for kind in ('cost', 'memory'):
    a, b = ({(p['id'], run['build']): (run['types'], run['reports']) for f in sorted((base / 'many-members').glob(f'{kind}*.json'))
             for p in json.loads(f.read_text())['results'] for run in p['runs']} for base in (recorded, rerun))
    different = [key for key in a.keys() & b.keys() if a[key] != b[key]]
    print(f'many-members/{kind}: ' + (f'{len(a.keys() & b.keys())} programs and builds, ' + (f'{len(different)} differ' if different else 'identical types and reports') if b else 'not rerun'))
    failed |= bool(different)
sys.exit(failed)
