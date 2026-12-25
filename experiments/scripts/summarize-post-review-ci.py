#!/usr/bin/env python3
"""Summarizes the checks of PR #13433 over time (report, Section on CI).

Reads the responses saved on 2026-12-20 (evidence/github/raw) and on 2026-12-23,
2026-12-24 and 2026-12-25 (post-review-2026-12-23, new-head-2026-12-23,
head-fc90becff-2026-12-23, status-2026-12-24 and head-cbd1deb0a-2026-12-25 beside
them), and the CI job logs saved with them, and writes results/summaries/post-review-ci.md and .json. It reads only
saved files; it contacts no service.
"""
import collections
import gzip
import json
import pathlib
import re

root = pathlib.Path(__file__).resolve().parents[2]
raw = root / 'evidence/github/raw'
late = raw / 'post-review-2026-12-23'
newest = raw / 'new-head-2026-12-23'
ansi = re.compile(r'(?:\x1b|\^\[)\[[0-9;]*m')


def load(path):
    return json.loads(path.read_text())


def conclusions(checks):
    return dict(collections.Counter(c['conclusion'] for c in checks).most_common())


def text(counts):
    return ', '.join(f'{v} {k}' for k, v in counts.items())


first = load(raw / 'pr-13433-check-runs.json')['check_runs']
reviewed = load(late / 'check-runs-7e62194e0.json')['check_runs']
updated = load(late / 'check-runs-bd0fe74d3.json')['check_runs']
jobs = load(late / 'run-51253326205-jobs.json')['jobs']
run = load(late / 'run-51253326205.json')
pull = load(late / 'pull.json')
threads = load(late / 'threads.json')['data']['repository']['pullRequest']
timeline = load(raw / 'status-recheck/pr-13433-timeline.json')
first_observed = (root / 'evidence/github/observed-at.txt').read_text().strip()
observed = (late / 'observed-at.txt').read_text().strip()
newest_observed = (newest / 'observed-at.txt').read_text().strip()
newest_pull = load(newest / 'pull.json')
newest_checks = load(newest / 'check-runs-e7d9df92c.json')['check_runs']
newest_run, newest_jobs = load(newest / 'run-51275532839.json'), load(newest / 'run-51275532839-jobs.json')['jobs']
newest_threads = load(newest / 'threads.json')['data']['repository']['pullRequest']


def state(pull, threads):
    return {
        **{k: pull[k] for k in ('state', 'draft', 'merged', 'commits', 'changed_files', 'additions', 'deletions')},
        'review_decision': threads['reviewDecision'],
        'labels': [x['name'] for x in pull['labels']],
        'body_starts_with': pull['body'].splitlines()[0],
        'threads': [{'resolved': t['isResolved'], 'outdated': t['isOutdated'], 'comments': len(t['comments']['nodes'])} for t in threads['reviewThreads']['nodes']],
    }


# What changed on the reviewed head between the two observations.
known = {c['id'] for c in first}
still = {c['id'] for c in reviewed}
added = sorted((c for c in reviewed if c['id'] not in known), key=lambda c: c['started_at'])
labels = [e for e in timeline if e.get('event') == 'labeled' and e['actor']['login'] != 'github-actions[bot]']

# Job logs: test counts, the tested merge, and the breaking change errors.
names = {j['id']: j['name'] for j in jobs}
tests, totals, errors, merges = [], {}, {}, set()
for path in sorted((late / 'ci-logs').glob('job-*.log.gz')):
    job = int(path.name[4:-7])
    log = ansi.sub('', gzip.decompress(path.read_bytes()).decode('utf8', 'replace'))
    merges |= set(re.findall(r'Merge ([0-9a-f]{40}) into ([0-9a-f]{40})', log))
    if job not in names:
        errors[job] = re.search(r'##\[error\](.*)', log).group(1).strip()
        continue
    for m in re.finditer(r'✓ +(?:\|?eslint-plugin\|? +)?tests/rules/(no-invalid-void-type|no-unnecessary-type-arguments)\.test\.ts \(([^)]*)\)', log):
        tests.append({'job': names[job], 'job_id': job, 'file': m.group(1), 'tests': m.group(2)})
    totals[names[job]] = [
        {'failed': int(f or 0), 'passed': int(p), 'skipped': int(s or 0)}
        for f, p, s in re.findall(r'\bTests +(?:(\d+) failed \| )?(\d+) passed(?: \| (\d+) skipped)?', log)
    ]

# The submitted candidate and the observations before it.
later = [{'observed_at': (raw / d / 'observed-at.txt').read_text().strip(), 'sha': s, 'check_runs': len(c), 'conclusions': conclusions(c)}
         for d, s in (('head-fc90becff-2026-12-23', 'fc90becff'), ('status-2026-12-24', 'fc90becff'), ('head-cbd1deb0a-2026-12-25', 'cbd1deb0a'))
         for c in [load(raw / d / f'check-runs-{s}.json')['check_runs']]]
last = raw / 'head-cbd1deb0a-2026-12-25'
last_checks, last_pull = load(last / 'check-runs-cbd1deb0a.json')['check_runs'], load(last / 'pull.json')
last_run, last_jobs = load(last / 'run-51758197360.json'), load(last / 'run-51758197360-jobs.json')['jobs']
last_names, last_tests, last_merges = {j['id']: j['name'] for j in last_jobs}, [], set()
for path in sorted((last / 'ci-logs').glob('job-*.log.gz')):
    log = ansi.sub('', gzip.decompress(path.read_bytes()).decode('utf8', 'replace'))
    last_merges |= set(re.findall(r'Merge ([0-9a-f]{40}) into ([0-9a-f]{40})', log))
    for m in re.finditer(r'✓ +(?:\|?eslint-plugin\|? +)?tests/rules/(no-invalid-void-type|no-unnecessary-type-arguments)\.test\.ts \(([^)]*)\)', log):
        last_tests.append({'job': last_names[int(path.name[4:-7])], 'file': m.group(1), 'tests': m.group(2)})

in_run = {j['id'] for j in jobs}
summary = {
    'first_observed_at': first_observed,
    'observed_at': observed,
    'reviewed_head': {
        'sha': reviewed[0]['head_sha'],
        'first': {'check_runs': len(first), 'conclusions': conclusions(first)},
        'later': {'check_runs': len(reviewed), 'conclusions': conclusions(reviewed)},
        'added': [{k: c[k] for k in ('id', 'name', 'conclusion', 'started_at')} for c in added],
        'replaced': [c['name'] for c in first if c['id'] not in still],
    },
    'labels_added_by_people': [{'label': e['label']['name'], 'at': e['created_at'], 'by': e['actor']['login']} for e in labels],
    'updated_head': {
        'sha': updated[0]['head_sha'],
        'check_runs': len(updated),
        'conclusions': conclusions(updated),
        'not_successful': [c['name'] for c in updated if c['conclusion'] != 'success'],
        'outside_the_ci_run': [c['name'] for c in updated if c['id'] not in in_run],
        'codecov': {c['name']: c['output']['title'] for c in updated if c['app']['slug'] == 'codecov'},
    },
    'ci_run': {'id': run['id'], 'head_sha': run['head_sha'], 'conclusion': run['conclusion'], 'attempt': run['run_attempt'], 'jobs': len(jobs),
               'job_conclusions': conclusions(jobs), 'updated_at': run['updated_at']},
    'tested_merges': [{'head': a, 'base': b} for a, b in sorted(merges)],
    'breaking_change_errors': errors,
    'rule_test_runs': tests,
    'test_totals': totals,
    'pull_request': state(pull, threads),
    'newest_head': {
        'observed_at': newest_observed,
        'sha': newest_pull['head']['sha'],
        'commits_after_updated_head': [
            {'sha': c['sha'], 'parents': [p['sha'] for p in c['parents']], 'subject': c['commit']['message'].splitlines()[0], 'date': c['commit']['committer']['date']}
            for c in load(newest / 'commits.json')[pull['commits']:]
        ],
        'check_runs': len(newest_checks),
        'conclusions': conclusions(newest_checks),
        'codecov': {c['name']: c['output']['title'] for c in newest_checks if c['app']['slug'] == 'codecov'},
        'ci_run': {'id': newest_run['id'], 'head_sha': newest_run['head_sha'], 'conclusion': newest_run['conclusion'], 'attempt': newest_run['run_attempt'],
                   'jobs': len(newest_jobs), 'job_conclusions': conclusions(newest_jobs), 'updated_at': newest_run['updated_at']},
        'pull_request': state(newest_pull, newest_threads),
    },
    'later_observations': later,
    'submitted_candidate': {
        'sha': last_pull['head']['sha'],
        'codecov': {c['name']: c['output']['title'] for c in last_checks if c['app']['slug'] == 'codecov'},
        'ci_run': {'id': last_run['id'], 'head_sha': last_run['head_sha'], 'conclusion': last_run['conclusion'], 'attempt': last_run['run_attempt'],
                   'jobs': len(last_jobs), 'job_conclusions': conclusions(last_jobs), 'updated_at': last_run['updated_at']},
        'tested_merges': [{'head': a, 'base': b} for a, b in sorted(last_merges)],
        'rule_test_runs': last_tests,
        'pull_request': state(last_pull, load(last / 'threads.json')['data']['repository']['pullRequest']),
    },
}
(root / 'results/summaries/post-review-ci.json').write_text(json.dumps(summary, indent=1) + '\n')

s = summary
lines = [
    '# Checks of PR #13433 over time', '',
    'Generated by `experiments/scripts/summarize-post-review-ci.py` from saved responses and job logs.', '',
    '| Observed (UTC) | Revision | Check runs | Conclusions |', '|---|---|---|---|',
    f'| {first_observed} | `7e62194e0` | {len(first)} | {text(conclusions(first))} |',
    f'| {observed} | `7e62194e0` | {len(reviewed)} | {text(conclusions(reviewed))} |',
    f'| {observed} | `bd0fe74d3` | {len(updated)} | {text(conclusions(updated))} |',
    f'| {newest_observed} | `e7d9df92c` | {len(newest_checks)} | {text(conclusions(newest_checks))} |',
    *[f"| {o['observed_at']} | `{o['sha']}` | {o['check_runs']} | {text(o['conclusions'])} |" for o in later], '',
    'Check runs added on `7e62194e0` after the first observation (the two Codecov runs replace earlier ones):', '',
    '| Started (UTC) | Name | Conclusion |', '|---|---|---|',
    *[f"| {c['started_at']} | {c['name']} | {c['conclusion']} |" for c in added], '',
    'Labels added by a person: ' + '; '.join(f"{e['label']} ({e['at']}, {e['by']})" for e in s['labels_added_by_people']) + '.', '',
    *[f'- Job {j}: {e}' for j, e in errors.items()], '',
    f"CI run {run['id']} on `bd0fe74d3`: {len(jobs)} jobs, {text(conclusions(jobs))}; attempt {run['run_attempt']}, finished {run['updated_at']}.",
    'Not successful on `bd0fe74d3`: ' + ', '.join(s['updated_head']['not_successful']) + '.', '',
    *[f'- {k}: {v}' for k, v in s['updated_head']['codecov'].items()],
    *[f"- CI tested the merge of `{m['head'][:9]}` into `{m['base'][:9]}`." for m in s['tested_merges']], '',
    f"CI run {newest_run['id']} on `e7d9df92c`: {len(newest_jobs)} jobs, {text(conclusions(newest_jobs))}; attempt {newest_run['run_attempt']}, finished {newest_run['updated_at']}.",
    *[f'- {k}: {v}' for k, v in s['newest_head']['codecov'].items()],
    *[f"- Commit after `bd0fe74d3`: `{c['sha'][:9]}` {c['subject']}" for c in s['newest_head']['commits_after_updated_head']],
    f"- First line of the pull request description: before {s['pull_request']['body_starts_with']!r}, now {s['newest_head']['pull_request']['body_starts_with']!r}.", '',
    '| Job | Test file | Tests |', '|---|---|---|',
    *[f"| {t['job']} | {t['file']} | {t['tests'].replace('|', chr(92) + '|')} |" for t in tests], '',
    '| Job | Passed | Skipped | Failed |', '|---|---|---|---|',
    *[f"| {name} | " + ' | '.join(' + '.join(str(x[k]) for x in v) for k in ('passed', 'skipped', 'failed')) + ' |' for name, v in sorted(totals.items())], '',
    '## The submitted candidate, `cbd1deb0a`', '',
    f"CI run {last_run['id']}: {len(last_jobs)} jobs, {text(conclusions(last_jobs))}; attempt {last_run['run_attempt']}, finished {last_run['updated_at']}.",
    *[f'- {k}: {v}' for k, v in s['submitted_candidate']['codecov'].items()],
    *[f"- CI tested the merge of `{m['head'][:9]}` into `{m['base'][:9]}`." for m in s['submitted_candidate']['tested_merges']], '',
    '| Job | Test file | Tests |', '|---|---|---|',
    *[f"| {t['job']} | {t['file']} | {t['tests'].replace('|', chr(92) + '|')} |" for t in last_tests], '',
]
(root / 'results/summaries/post-review-ci.md').write_text('\n'.join(lines))
print('\n'.join(lines))
