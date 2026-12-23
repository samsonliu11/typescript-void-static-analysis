# Validation of release 1.1.0

Made on 2026-12-23 (UTC). The records of release 1.0.0 are in the parent directory,
unchanged; their section numbers are those of release 1.0.0.

| File | Content |
| --- | --- |
| `technical-review.md` | the review of the changes: errors found and corrected, weak points that remain |
| `rerun-steps.txt` | exit status, duration and 1-minute load average of every step of the rerun |
| `rerun-comparison.txt` | output of `scripts/compare-results.py` for the recorded and the rerun results |
| `check-repository.log` | output of `scripts/check-repository.py` |

## Rerun of the experiments of Section 14

The scripts were copied to an empty directory without the results. The seven builds
that Section 14 uses were made again, and every experiment under "After the
review" in [REPRODUCIBILITY.md](../../../REPRODUCIBILITY.md) ran once.

- Every step ended with exit status 0, and all 11 result files have the same
  outcomes as the recorded ones.
- The rerun used ESLint 10.17.0 and `@typescript-eslint/parser` 8.77.0, because the
  shared checkout had been updated. Eight of the 11 files had been recorded with
  10.16.0 and 8.76.0. The update changed no outcome.
- As for release 1.0.0, the `sources` corpus was read from an export of `7e62194e0`.

Three builds of release 1.0.0 (baseline, v2.0.0 and v2.0.0-allfixes) ran with the
new one as controls. Their results equal the record of release 1.0.0;
`summarize-post-review.py` stops if they do not.

## Regenerated from the raw data

In a copy, the summaries, the appendix tables, the source excerpts and the figures
were generated again: identical, except for the `/ID` entry of the figures' PDF files,
which depends on the directory. All 91 pages of the PDF were inspected as images.

## Not repeated or not done

- The experiments of release 1.0.0 with the other eight builds, and all timings.
- Any performance measurement of `bd0fe74d3`.
- A fresh clone and installation of typescript-eslint, or a run on another machine.
- The author's own checks in `evidence/implementation/author-checks`. They are copies;
  only their counts were compared with the text.
