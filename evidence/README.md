# Evidence

| Path | Content |
| --- | --- |
| `github/raw` | responses of GitHub's read-only API about issue #8113, pull request #13433 and related items; `github/observed-at.txt` has the time |
| `github/raw/ci-logs` | logs of 20 of the 29 jobs of CI run 50605453973 (gzip) |
| `github/raw/review-snapshot-2026-12-20T18-11Z` | the review of #13433 |
| `github/raw/status-recheck` | the state of #13433 on 2026-12-23 |
| `github/raw/typescript`, `github/raw/related` | TypeScript issues, pull requests and releases; related typescript-eslint issues |
| `baseline/rule-history.txt` | upstream commits that changed the rule before the baseline |
| `implementation/milestones.json` | commits, tags and diff sizes of the five milestones |
| `validation` | logs of the checks and of the rerun made for this repository |

The API responses are unchanged except for one thing: in
`issue-1847-timeline.json`, `issue-4436-timeline.json` and
`issue-8113-timeline.json`, personal e-mail addresses from commit metadata are
replaced by `[email redacted]`, and one link in an unrelated cross-reference by
`[session link redacted]`. The report uses neither.

Names, comments and reviews belong to their authors. Nothing was posted to
GitHub to collect this evidence.
