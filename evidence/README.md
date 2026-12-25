# Evidence

| Path | Content |
| --- | --- |
| `github/raw` | responses of GitHub's read-only API about issue #8113, pull request #13433 and related items; `github/observed-at.txt` has the time |
| `github/raw/ci-logs` | logs of 20 of the 29 jobs of CI run 50605453973 (gzip) |
| `github/raw/review-snapshot-2026-12-20T18-11Z` | the review of #13433 |
| `github/raw/status-recheck` | the state of #13433 on 2026-12-23 |
| `github/raw/post-review-2026-12-23` | the state of #13433 at `bd0fe74d3`, the checks of both heads, CI run 51253326205 and logs of 16 of its 29 jobs, and the logs of the three failed breaking-change checks (gzip) |
| `github/raw/new-head-2026-12-23` | the state of #13433 at `e7d9df92c`, its checks and CI run 51275532839 |
| `github/raw/head-fc90becff-2026-12-23` | the state of #13433 at `fc90becff`, its checks and CI run 51301425212, and issue #8113 |
| `github/raw/status-2026-12-24` | the state of #13433 and #8113 on 2026-12-24, with the author's answers in the review threads |
| `github/raw/head-cbd1deb0a-2026-12-25` | the state of #13433 at `cbd1deb0a`, the submitted candidate: its checks, CI run 51758197360, logs of 16 of its 29 jobs (gzip), the commit with its tree, issue #8113, and `codecov.json` with figures from Codecov's public API |
| `github/raw/typescript`, `github/raw/related` | TypeScript issues, pull requests and releases; related typescript-eslint issues |
| `baseline/rule-history.txt` | upstream commits that changed the rule before the baseline |
| `implementation/milestones.json` | commits, tags and diff sizes of the five milestones |
| `implementation/post-review-commits.json`, `post-review.patch` | the seven correction commits after the review, and their combined change |
| `implementation/later-commits.json` | the two commits after `bd0fe74d3`, with the Git object ids that show which files are unchanged |
| `implementation/local-variants.json` | hashes, dates, subjects and sizes of the four local commits with other limits, which are not published; the source of one of them, `a30589dd9`, is published as `cbd1deb0a` |
| `implementation/submitted-candidate.json` | `cbd1deb0a` and the original experimental commit `a30589dd9`: identical tree, parent, dates and messages |
| `implementation/author-checks` | the author's own checks of the corrections; see the README there |
| `validation` | technical review, checks and rerun made for release 1.0.0, unchanged |
| `validation/1.1.0` | the same for release 1.1.0 |
| `validation/1.2.0` | exit status and duration of the steps rerun for version 1.2.0, the comparison with the recorded results, and the output of the repository checks |
| `validation/1.2.0/many-members` | the same for the steps on classes with many members, repeated on an idle machine with the published builds only |
| `validation/1.2.0/submitted-candidate` | the decisions recorded for the member limit, repeated with the public commit `cbd1deb0a`, and the examples of the review on that commit |

The API responses are unchanged except for one thing: in
`issue-1847-timeline.json`, `issue-4436-timeline.json`,
`issue-8113-timeline.json`, `new-head-2026-12-23/commits.json`,
`head-fc90becff-2026-12-23/commits.json` and `head-cbd1deb0a-2026-12-25/commits.json`, personal e-mail
addresses from commit metadata are replaced by `[email redacted]`, and one link in an unrelated cross-reference by
`[session link redacted]`. The report uses neither.

Names, comments and reviews belong to their authors. Nothing was posted to
GitHub to collect this evidence.
