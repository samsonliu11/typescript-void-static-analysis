# Changelog

Versions of the report and its data. The tags `void-analysis-v1.0.0` to
`void-analysis-v2.0.0` belong to the implementation in the author's fork of
typescript-eslint, not to this repository.

## After 1.1.0

- README: the abstract, short reproduction steps, a BibTeX entry and a table of the
  two kinds of versions. The report, its data and its scripts are those of 1.1.0.

## 1.1.0 (2026-12-23)

Adds the corrections that the author made after the review. The results,
evidence and validation records of 1.0.0 are kept unchanged.

- New Section 14, *Post-Review Algorithmic Refinement and Empirical Evaluation*,
  about commit `bd0fe74d3`: root causes and corrections of RV1 to RV5, the queue
  and the budget of 50 expansions, and what the corrections leave open. The
  limitations and the conclusion are now Sections 15 and 16.
- New results in `results/raw/post-review`: the 97 cases, the tuple rest shapes,
  the 15 cases from the review and the 1,377 uses in real code, with three builds of
  1.0.0 as controls; 12 probes for remaining errors; measurements of the budget; a
  count of how much of the corrected code the experiments reach.
- CI (Section 13): the state of the checks at four observations, among them the
  failures after the *breaking change* label and the 29 jobs of the corrected
  revision. Release 1.0.0 gave only the first.
- Section 14.5 settles how many of the 15 review cases fail at `7e62194e0`: seven,
  of which one is a stack overflow. Working notes had also said six.
- Figures 13 and 14 are new; Figures 7, 8 and 12 have the new commit in addition.

### Not included

- Performance measurements of `bd0fe74d3`.
- An independent review of the corrections. The pull request was open, under review
  and not merged when it was last observed (2026-12-23T07:33:04Z).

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
