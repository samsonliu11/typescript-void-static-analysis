# Changelog

Versions of the report and its data. The tags `void-analysis-v1.0.0` to
`void-analysis-v2.0.0` belong to the implementation in the author's fork of
typescript-eslint, not to this repository.

## 1.2.0 (2026-12-25)

Reorganizes the report, adds the revisions made after `bd0fe74d3`, and adds
complete editions in Simplified and Traditional Chinese. The results, evidence and
validation records of 1.0.0 and 1.1.0 are kept unchanged.

- The report has the sections of a research report: background, related work, problem
  definition, approach, implementation, methodology, results, discussion, error
  analysis, threats to validity, limitations. Appendix G.6 maps the sections of 1.1.0
  to the new ones; older scripts and records keep the old numbers.
- `cbd1deb0a`, pushed to the pull request on 2026-12-25, is the submitted candidate. It
  counts the 50 types per declaration for each member of a class and expands at most 5,000
  different types for the class (the member limit). The experiments measured it as
  `a30589dd9`, the original experimental commit, whose source tree is identical
  (`evidence/implementation/submitted-candidate.json`). The recorded decisions were
  repeated with the public commit (`evidence/validation/1.2.0/submitted-candidate`).
- The final comparison of `fc90becff`, the member limit and the selective member limit on
  712 programs and 2,400 random classes (`results/raw/final-comparison`, Section 8.7.4).
  The submitted candidate corrects 145 missed reports and loses nine, all in classes with
  more than 5,000 different types. Section 12.2 lists its known limitations.
- New results in `results/raw/subsequent-revisions` for `fc90becff`, an earlier commit
  of the pull request, and for two local variants of the limit (shared, selective) that
  are not part of it and whose source is not published: the earlier datasets again, and
  71 new programs with class fields, finite and endless inferred types, and classes with
  many fields.
- `fc90becff` corrects the false reports on class fields and introduces a missed
  report in classes with more than 50 of them (Sections 8.4.3 and 10.6).
- The cost of the later revisions in time and heap (Section 8.7.3). It is not
  comparable with the performance experiments of 1.0.0. The report gives a
  repetition on the idle machine (`cost-idle.json`), because the first run (`cost.json`)
  was made under load.
- New results in `results/raw/many-members` for classes with many members (Section 8.7.4):
  decisions, processor instructions, types and memory of `bd0fe74d3`, `fc90becff`, the four
  limit variants and ten rejected designs. The selective member limit (`3b4194e56`) and the
  selective limit (`46521b69b`) are kept as experimental alternatives and are not published.
  The section confirms that the cost of the selective limit grows with the product of
  members and declarations, and lists what the member limit does not solve. An earlier
  single run had given 6.7 and 10.0 s for the most expensive lints; on the idle machine
  they take 2.3 and 2.7 s.
- Table 8 separates published versions, prototypes, local variants, rejected designs and ideas.
- The status of the pull request on 2026-12-25T08:54:56Z: open, review required, not
  merged, all 34 checks passed; the author had resolved the four review threads, and no
  reviewer had responded.
- `report/build.sh` builds all editions; the figures and tables of the Chinese editions
  are generated from the same results. `scripts/check-repository.py` also compares the
  three editions.
- README in three languages, with an experiment table and a quick verification.
- Corrections to the text of 1.0.0 and 1.1.0; the measurements are unchanged. Four
  overheads had been computed from rounded medians: experiment E at depth 1 is 11.1 ms
  (not 11.2), experiment F 26.4 ms on the negative chain (not 26.5) and 614.9 ms on the
  hub (not 614.8), and allowlists cost up to 4.0 ms (not 4.1). Experiment K has eight
  presets, not nine, and they are defined in `experiments/benchmarks/scaling.mts`.
- The abstract, the discussion and the conclusion named 120 ms as the highest overhead.
  They now also give the 615 ms of the largest hub graph (experiment F), which 1.0.0
  and 1.1.0 gave only in their performance sections.

### Not included

- The performance experiments A to K for the revisions after `v2.0.0`.
- An independent review of the corrections, or of the translations.
- The source of the three local variants and of the ten rejected designs. Their recorded
  results cannot be reproduced from this repository (Section 11.4).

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
