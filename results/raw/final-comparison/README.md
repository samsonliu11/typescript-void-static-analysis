# Final comparison before the submission

Made on 25 December 2026, before `cbd1deb0a` was pushed (Section 8.7.4 of the report).

| Name in the files | Commit | Limit |
| --- | --- | --- |
| B | `fc90becff`, the head of the pull request at that time | 50 types per declaration for the class |
| T | `a30589dd9`, published as `cbd1deb0a` with the same source tree | the member limit: 50 types per declaration for each member, 5,000 in all |
| ET | `3b4194e56`, not published | the selective member limit |

| File | Content |
| --- | --- |
| `decisions.csv` | 712 programs: expected number of reports (`?` if the reference semantics gives none) and reports of each build |
| `programs.json.gz` | the programs, in the order of the column `number` |
| `changed-cases.md` | the 170 decisions that differ from `fc90becff`, and the 43 that all three builds miss |
| `random-classes.csv` | 2,400 random classes: sizes, reports of each build, and reports of a search without limits |
| `work-time-memory.md` | expansions, visits, time and memory; `work/` has the samples |
| `work/mixed.txt` | where the exception of the selective member limit ends |
| `work/stack.txt` | stack overflows of the compiler on deeply nested calls |
| `real-uses.txt` | the 1,377 uses: identical reports, positions, messages and fixes in the three builds |

The scripts of this comparison are not included, because they also build `3b4194e56`.
The programs are synthetic and were written by the author, partly with knowledge of the code.
