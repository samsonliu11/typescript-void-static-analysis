# Technical review of report TR-VOID-13433, release 1.1.0

Reviewed on 2026-12-23 (UTC), before the release.

**Who reviewed.** This is a self-review with AI-assisted tools. The reviewer is not
independent of the author of the report or of the implementation. No outside reviewer has
read the report.

**How.** The new text was read against the raw results, the saved GitHub responses, the
CI logs and the code at `bd0fe74d3`. `check-repository.py` recounts the main
numbers of Sections 13 and 14 from the raw files, not from the summaries. The experiments
were repeated from new builds (`README.md` in this directory).

## Questions settled from the evidence

| Question | Answer | Evidence |
| --- | --- | --- |
| Does v2.0.0 fail six or seven of the 15 review cases? | Seven: six wrong decisions (R1a, R1b, R2a, R3a, R3c, R4a) and one stack overflow (R5a). | `results/raw/review` and `results/raw/post-review/review`, which agree |
| Did all checks pass on the original revision? | On 2026-12-20, all 37. After the *breaking change* label of 2026-12-21, two new runs of *Validate Breaking Change PR* failed. No test failed. | `github/raw/pr-13433-check-runs.json`, `post-review-2026-12-23/check-runs-7e62194e0.json`, three job logs |
| How many CI jobs and checks on `bd0fe74d3`? | 29 jobs in the CI run, all successful; 33 of 34 checks. Working notes had said 26 jobs. | `post-review-2026-12-23/run-51253326205-jobs.json`, `check-runs-bd0fe74d3.json` |
| Does the real-code comparison confirm the corrections? | No. None of the 1,377 uses reaches the corrected code. | `results/raw/post-review/budget/usage.json` |
| Do the corrections resolve all known defects? | No (Section 14.8). | `results/raw/post-review/review/probes.json` |

## Errors found and corrected

| # | Where | Error | Correction |
| --- | --- | --- | --- |
| 1 | Release 1.0.0, Section 13 | It gave the state of the checks on 2026-12-20 only, although the label of 2026-12-21, which it mentions, had made a check fail. | Section 13.4 has the checks at four observations. |
| 2 | Release 1.0.0, Section 12.4 | It left open whether the corpora contain the patterns of the review. | Measured (Section 14.7) |
| 3 | Release 1.0.0, Figure 12 | The grid lines did not match the cells. | Redrawn |
| 4 | Release 1.0.0, `BUILD.md` | It said that all builds give the same bytes. The figures' PDF files have a directory-dependent identifier. | Stated |
| 5 | Drafts of this release | `bd0fe74d3` was called the head of the pull request. Two commits were added while the report was being written. | Section 13.6; the rule's files are unchanged in them |
| 6 | Drafts of this release | The documentation was said to list `resolve<void>();` as correct. `e7d9df92c` corrects that. | Sections 14.8 and 15.3, Table 25 |
| 7 | Drafts of this release | The first version of `budget-boundary.mts` had programs without end that never reached the walk. The counters showed it. | Programs changed; the counters are part of the result |

## Weak points that remain

1. **One person wrote the corrections, the tests, the cases and the probes**, with AI-assisted
   tools. The reviewer who found the defects has not answered.
2. **The evidence for the corrections is made of programs written for them.** The suite has
   one case that changes, the real code none.
3. **Six of the 12 probes are decided wrongly at `bd0fe74d3`.** Others like them are likely.
   Four are false reports that the released rule does not make.
4. **The budget of 50 is not derived from data**, and that the walk always ends rests on an
   assumption about types without a symbol (Section 14.3).
5. **The speed of `bd0fe74d3` was not measured** for this report.
6. **The recorded results come from two versions of ESLint and the parser** (Appendix H).
   The rerun with the newer one gives the same outcomes.
7. The weak points of release 1.0.0 (`../technical-review.md`) still hold, except that the
   suite's gap for RV1 and RV3 to RV5 is now measured.
