# Validation of this repository

Made on 2026-12-23 (UTC) for the first release.

| File | Content |
| --- | --- |
| `technical-review.md` | the review of the report: errors found and corrected, weak points that remain |
| `rerun-steps.txt` | exit status, duration and 1-minute load average of every step of the rerun |
| `rerun-comparison.txt` | output of `scripts/compare-results.py` for the recorded and the rerun results |
| `check-repository.log` | output of `scripts/check-repository.py` |

## Rerun of the deterministic experiments

The repository was copied to an empty directory without its results, and the
eleven builds were made again with `build-variants.sh`. Then every step of the
table in [REPRODUCIBILITY.md](../../REPRODUCIBILITY.md) and the four
verifications of the prototype corrections ran once.

- Every step ended with exit status 0. (`rerun-steps.txt` does not list the D2
  comparison in `no-unnecessary-type-arguments`, which was run separately.)
- Every outcome was the same as the recorded one: the 97 cases on ten builds with
  and without type information, 18 tuple rest shapes, 1,377 occurrences in real
  code, 574 units of the rule's own tests, the compiler witnesses and the 60 runs
  of the review cases.
- The text outputs (`tuple-rest.txt`, `void-omission.log`,
  `explain-figure-examples.txt`, `trace-figure5.txt`,
  `constructor-unnecessary-type-arguments.txt`) and the logs and test patches of
  the four corrections were identical. The 11 tests that fail with the D3
  correction are those of `use-site-omission-changed-tests.txt`.
- The search counters of all 65 benchmark scenarios and the numbers of reports of
  v2.0.0 in them were the same. They come from runs of `bench.mts` with one
  iteration and without forced garbage collection; the timings of these runs
  were discarded. The other builds were not run on these scenarios again.
- Review finding RV5: the stack overflowed with all four stack sizes, and the
  probe without recursion found a new type object at each of 3,000 levels, as
  recorded.
- One difference has no effect on the outcomes. The `sources` corpus was read
  from an export of commit `7e62194e0`, not from the checkout, because the
  checkout had newer commits by then. The export lacks one generated file that
  Git does not track (`packages/types/src/generated/ast-spec.ts`), so 976 files
  were linted instead of 977. That file has no `void` type argument.
- `results/raw/correctness/cases.json` was replaced by the file of the rerun. The
  outcomes are the same; the notes of the cases now have the section numbers of
  the report.

The machine was the one of the recorded runs. The builds used the installed
packages of the same checkout, so the rerun tests the scripts and the
determinism of the results, not another environment.

## Not repeated

- The timings of experiments A to I and K and the memory runs, because the
  machine was under heavy load from other work.
- Experiment J (parser backends). The verifications of the corrections ran the
  same test files on the three backends, but only at v2.0.0.
- A fresh clone and installation of typescript-eslint, as described under "Setup"
  in REPRODUCIBILITY.md.

## Regenerated from the raw data

The CSV files, summaries, appendix tables and plots were deleted in a copy and
generated again: identical. A build of the PDF from scratch in another directory
gave the same bytes. All pages of the PDF were inspected as images.
