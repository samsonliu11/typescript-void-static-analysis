# Evidence

| Path | Content |
| --- | --- |
| `github/raw` | responses of GitHub's read-only API about issue #8113, pull request #13433 and related items; `github/observed-at.txt` has the time |
| `github/raw/ci-logs` | logs of 20 of the 29 jobs of CI run 50605453973 (gzip) |
| `github/raw/review-snapshot-2026-12-20T18-11Z` | the review of #13433 |
| `github/raw/status-recheck` | the state of #13433 on 2026-12-23 |
| `github/raw/post-review-2026-12-23` | the state of #13433 at `bd0fe74d3`, the checks of both heads, CI run 51253326205 and logs of 16 of its 29 jobs, and the logs of the three failed breaking-change checks (gzip) |
| `github/raw/new-head-2026-12-23` | the state of #13433 at `e7d9df92c`, its checks and CI run 51275532839 |
| `github/raw/typescript`, `github/raw/related` | TypeScript issues, pull requests and releases; related typescript-eslint issues |
| `baseline/rule-history.txt` | upstream commits that changed the rule before the baseline |
| `implementation/milestones.json` | commits, tags and diff sizes of the five milestones |
| `implementation/post-review-commits.json`, `post-review.patch` | the seven correction commits after the review, and their combined change |
| `implementation/later-commits.json` | the two commits after `bd0fe74d3`, with the Git object ids that show which files are unchanged |
| `implementation/author-checks` | the author's own checks of the corrections; see the README there |
| `validation` | technical review, checks and rerun made for release 1.0.0, unchanged |
| `validation/1.1.0` | the same for release 1.1.0 |

The API responses are unchanged except for one thing: in
`issue-1847-timeline.json`, `issue-4436-timeline.json`,
`issue-8113-timeline.json` and `new-head-2026-12-23/commits.json`, personal e-mail
addresses from commit metadata are replaced by `[email redacted]`, and one link in an unrelated cross-reference by
`[session link redacted]`. The report uses neither.

Names, comments and reviews belong to their authors. Nothing was posted to
GitHub to collect this evidence.
