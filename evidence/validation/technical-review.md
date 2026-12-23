# Technical review of report TR-VOID-13433

Reviewed on 2026-12-23 (UTC), before the first release.

**Who reviewed.** This is a self-review with AI-assisted tools, made as a
separate pass after the text was finished. The reviewer is not independent of
the author. An outside reviewer has not read the report.

**How.** The full text was read against its sources: the implementation at
`7e62194e0`, the baseline at `05c212380`, the saved GitHub responses, the raw
results and the scripts. The numbers were recomputed (`check-repository.log`),
the tables and plots regenerated from the raw data, and the deterministic
experiments repeated from new builds (`README.md` in this directory).

## Errors found and corrected

| # | Where | Error | Correction |
| --- | --- | --- | --- |
| 1 | Section 10.4, Figure 8b | The second lint of experiment D was described as a lint of a *new* program, and its cost as the cost of "each later program". `coldstart.mts` lints the same program twice, so the second lint is a warm one. The text also said that the first lint includes loading the code; the modules are loaded before the measurement. | Text, figure and summary now say what was measured. The numbers did not change. |
| 2 | Section 10 | The upper end of the recorded `CPU_Speed_Limit` was given as 91. The log and Table 23 have 89. | 89 |
| 3 | Abstract | "Eleven builds" are judged against the reference semantics. Eleven were built; the counter build is not judged. | ten |
| 4 | Section 5.1 | "Three correction builds"; there are four. | four |
| 5 | Section 5.4 | The 27 receiving declarations were said to cover the 1,027 package occurrences. They cover all 1,377. | 1,377 |
| 6 | Section 15.2 | The reference semantics was called independent of the implementation's tests. The same author wrote both. | "written from the issue instead of from its own tests" |
| 7 | Section 11.7 and others | The labels R1 to R5 stood both for rules of the reference semantics and for findings of the review. | The findings are RV1 to RV5. |
| 8 | `evidence/github/raw` | Three timelines contained e-mail addresses of other contributors and an unrelated session link. | Redacted (`evidence/README.md`) |
| 9 | `BUILD.md`, `r5-stack-size.sh` | The list of TeX packages had three names that do not exist and lacked three packages; the script was not executable although the guide runs it directly. | List derived from the files that the build loads; file mode set. |

## Claims checked without a finding

- Section 3: the dates of the timeline against the saved API responses; the
  commit parents and the merge base (the first milestone's only parent is the
  baseline, which Codecov also names as its comparison commit).
- Sections 6 and 7: file lengths and changed lines; the order and the content of
  the rules in Section 7.3 against `getTypeParameterUses.ts`; the pseudocode of
  Listing 1 against `typeParameterAcceptsVoid`; the argument for the negative
  cache; the count `n(n+5)` against the counters.
- Sections 9 to 12: the times and counts in the text against the tables of
  Appendix C and the summaries.
- Section 13: commits, files, lines, checks and both coverage figures against
  the saved responses. The project figure (91.06 %) and the patch figure
  (100 %) are kept apart.
- Status: every statement about the pull request says that it is open, under
  review and not merged, with the time of the observation.

## Weak points that remain

1. **One person set the ground truth.** The reference semantics, the
   classification of the 27 declarations and the implementation have the same
   author. The precision of 1.000 has to be read with that in mind.
2. **The suite missed four of the reviewer's five findings.** It has no case for
   RV1, RV3, RV4 or RV5, and none was added after the review, so the suite's
   recall and precision overstate the correctness of v2.0.0.
3. **The timed runs were made on a throttled laptop.** The speed limit moved
   between 31 and 89 % during the runs. Comparisons within one suite are
   interleaved; comparisons between suites are not safe.
4. **The timed experiments were not repeated for the release.** The machine was
   under heavy load. Only the deterministic outcomes were checked again (`README.md`).
5. **The real-world corpora are declaration files** and the sources of one
   repository. They say little about application code.
6. **RV5 is not fully explained.** The recorded stack has 45 frames; what uses
   up the stack was not established (Section 11.7).
7. **The order of D1 to D3 and the review** rests on file times of one machine
   (Section 11.7).
8. **The scripts were not tried on another machine** or on Linux.
