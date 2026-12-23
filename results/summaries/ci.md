# CI evidence for PR #13433

Observed 2026-12-20T09:21:13Z (saved API responses and job logs in `evidence/github/raw`).

- Head `7e62194e0f5b3c62c510092b26286acbb96424b5`, base `923f347781ebedf7ef0b0745ebea452bbece34e8`; open, draft False, merged False.
- 5 commits, 19 files, +4768 / -770 lines.
- 37 check runs on the head commit: 37 success.
- CI workflow run 50605453973 (success), 29 jobs: https://github.com/typescript-eslint/typescript-eslint/actions/runs/50605453973
- codecov/project: 91.06% (-0.29%) compared to 05c2123
- codecov/patch: 100.00% of diff hit (target 90.00%)
- Codecov comment: "All modified and coverable lines are covered by tests."

| Codecov total | base (main) | head | change |
|---|---|---|---|
| Coverage | 91.34% | 91.06% | -0.29% |
| Files | 558 | 564 | +6 |
| Lines | 19544 | 20014 | +470 |
| Branches | 6088 | 6312 | +224 |
| Hits | 17853 | 18225 | +372 |
| Misses | 1021 | 1077 | +56 |
| Partials | 670 | 712 | +42 |

| Job | Test file | Tests |
|---|---|---|
| Run Unit Tests (eslint-plugin, oldest TypeScript, 2/2) | no-invalid-void-type | 311 tests \| 2 skipped |
| Run Unit Tests (eslint-plugin, oldest TypeScript, 2/2) | no-unnecessary-type-arguments | 73 tests |
| Run Unit Tests with Project Service (tsrs, ubuntu-latest) | - | no rule test file of this rule ran in this job |
| Run Unit Tests with Project Service (eslint-plugin, tsgo, 3/4) | no-unnecessary-type-arguments | 73 tests |
| Run Unit Tests with Project Service (eslint-plugin, tsgo, 4/4) | no-invalid-void-type | 311 tests \| 4 skipped |
| Run Unit Tests (ubuntu-latest, 24, eslint-plugin, --shard=4/4) | no-invalid-void-type | 311 tests |
| Run Unit Tests (ubuntu-latest, 18, eslint-plugin, --shard=4/4) | no-invalid-void-type | 311 tests |
| Run Unit Tests (ubuntu-latest, 18, eslint-plugin, --shard=3/4) | no-unnecessary-type-arguments | 73 tests |
| Run Unit Tests (ubuntu-latest, 24, eslint-plugin, --shard=3/4) | no-unnecessary-type-arguments | 73 tests |

Job logs were saved for 20 of the 29 jobs (evidence/github/raw/ci-logs/job-ids.txt).
