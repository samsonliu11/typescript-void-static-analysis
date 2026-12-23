#!/usr/bin/env python3
"""Summarizes the CI evidence of PR #13433 (report Chapter 13).

Reads evidence/github/raw (check runs, the Codecov comment and the CI job
logs saved at the observation time) and writes results/summaries/ci.md and
ci.json. It reads only saved files; it contacts no service.
"""
import gzip, json, pathlib, re

root = pathlib.Path(__file__).resolve().parents[2]
raw = root / 'evidence/github/raw'
# The saved logs contain escape sequences both as bytes and as text (^[[).
ansi = re.compile(r'(?:\x1b|\^\[)\[[0-9;]*m')

pr = json.loads((raw / 'pr-13433.json').read_text())
checks = json.loads((raw / 'pr-13433-check-runs.json').read_text())['check_runs']
run = json.loads((raw / 'ci-run-50605453973.json').read_text())
jobs = json.loads((raw / 'ci-run-50605453973-jobs.json').read_text())['jobs']
observed = (root / 'evidence/github/observed-at.txt').read_text().strip()
codecov = next(c for c in json.loads((raw / 'issue-13433-comments.json').read_text()) if c['user']['login'] == 'codecov[bot]')['body']

conclusions = {}
for c in checks:
    conclusions[c['conclusion']] = conclusions.get(c['conclusion'], 0) + 1
codecov_checks = {c['name']: c['output']['title'] for c in checks if c['app']['slug'] == 'codecov'}
diff = re.search(r'```diff\n(.*?)```', codecov, re.S).group(1)
def row(name):
    m = re.search(rf'^[+-]? *{name} +(\S+) +(\S+) +(\S+)', diff, re.M)
    return {'base': m.group(1), 'head': m.group(2), 'change': m.group(3)}
coverage = {k: row(k) for k in ['Coverage', 'Files', 'Lines', 'Branches', 'Hits', 'Misses', 'Partials']}

# Rule test files per job, from the vitest summaries in the job logs.
job_names = {str(j['id']): j['name'] for j in jobs}
tests = []
for log in sorted((raw / 'ci-logs').glob('job-*.log.gz')):
    job_id = log.name[4:-7]
    text = ansi.sub('', gzip.decompress(log.read_bytes()).decode('utf8', 'replace'))
    for m in re.finditer(r'✓ +(?:eslint-plugin +)?tests/rules/(no-invalid-void-type|no-unnecessary-type-arguments)\.test\.ts \(([^)]*)\)', text):
        tests.append({'job': job_names.get(job_id, job_id), 'job_id': job_id, 'file': m.group(1), 'tests': m.group(2)})
    if 'tsrs' in job_names.get(job_id, '') and not any(t['job_id'] == job_id for t in tests):
        tests.append({'job': job_names[job_id], 'job_id': job_id, 'file': None, 'tests': 0, 'note': 'no rule test file of this rule ran in this job'})

summary = {
    'observed_at': observed,
    'pull_request': {k: pr[k] for k in ['number', 'html_url', 'state', 'draft', 'merged', 'created_at', 'commits', 'changed_files', 'additions', 'deletions']},
    'head_sha': pr['head']['sha'], 'base_sha': pr['base']['sha'],
    'check_runs': len(checks), 'check_run_conclusions': conclusions,
    'ci_run': {'id': run['id'], 'url': run['html_url'], 'conclusion': run['conclusion'], 'head_sha': run['head_sha'], 'jobs': len(jobs)},
    'codecov_checks': codecov_checks, 'codecov_coverage_diff': coverage,
    'codecov_patch_statement': re.search(r':white_check_mark: (All modified and coverable lines are covered by tests\.)', codecov).group(1),
    'rule_test_runs': tests,
}
(root / 'results/summaries/ci.json').write_text(json.dumps(summary, indent=1) + '\n')

lines = [f'# CI evidence for PR #{pr["number"]}', '', f'Observed {observed} (saved API responses and job logs in `evidence/github/raw`).', '',
         f'- Head `{pr["head"]["sha"]}`, base `{pr["base"]["sha"]}`; {pr["state"]}, draft {pr["draft"]}, merged {pr["merged"]}.',
         f'- {pr["commits"]} commits, {pr["changed_files"]} files, +{pr["additions"]} / -{pr["deletions"]} lines.',
         f'- {len(checks)} check runs on the head commit: ' + ', '.join(f'{v} {k}' for k, v in conclusions.items()) + '.',
         f'- CI workflow run {run["id"]} ({run["conclusion"]}), {len(jobs)} jobs: {run["html_url"]}',
         *[f'- {k}: {v}' for k, v in codecov_checks.items()],
         f'- Codecov comment: "{summary["codecov_patch_statement"]}"', '',
         '| Codecov total | base (main) | head | change |', '|---|---|---|---|',
         *[f'| {k} | {v["base"]} | {v["head"]} | {v["change"]} |' for k, v in coverage.items()], '',
         '| Job | Test file | Tests |', '|---|---|---|',
         *[f'| {t["job"]} | {t["file"] or "-"} | {(t["tests"] or t.get("note")).replace("|", chr(92) + "|")} |' for t in tests],
         '', f'Job logs were saved for {len(list((raw / "ci-logs").glob("job-*.log.gz")))} of the {len(jobs)} jobs (evidence/github/raw/ci-logs/job-ids.txt).']
(root / 'results/summaries/ci.md').write_text('\n'.join(lines) + '\n')
print('\n'.join(lines))
