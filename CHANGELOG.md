# Changelog

Versions of the report and its data. The tags `void-analysis-v1.0.0` to
`void-analysis-v2.0.0` belong to the implementation in the author's fork of
typescript-eslint, not to this repository.

## 1.0.0 (2026-12-23)

First release.

- Report TR-VOID-13433 as PDF and Markdown: history, design, implementation and
  evaluation of typescript-eslint pull request #13433 at `7e62194e0`.
- Correctness suite (97 cases, ten builds), differential evaluation on four
  corpora, performance experiments A to K, with raw results.
- Three defects found by the study (D1 to D3) with prototype corrections, and
  reproductions of the five findings of the pull request's review (RV1 to RV5,
  found by the reviewer).
- Evidence from GitHub, observed on 2026-12-20 and 2026-12-23. The pull request
  was open, under review and not merged.

### Not included

- Corrections made to the pull request after `7e62194e0`. If they lead to a
  further milestone, the experiments have to be run again for it.
