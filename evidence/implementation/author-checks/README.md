# The author's checks of the corrections

These files come from the author's work on the corrections of RV1 to RV5
(commits `070a1c070` to `bd0fe74d3`), made between 2026-12-20 and 2026-12-23. They are
copies. They document self-checking by the author with AI-assisted tools, not an
independent review. The measurements of the report are in
`results/raw/post-review` and do not depend on these files. The report uses them in
Sections 14.5 and 14.10. They name the findings A to E instead of RV1 to RV5.

| File | Content |
| --- | --- |
| `threads.txt` | 13 examples from the review threads at `7e62194e0` and `bd0fe74d3` |
| `regression-matrix.csv`, `red-green.txt` | the 53 new tests on both commits |
| `mutants.txt` | 12 changes that undo or distort a part of the corrections, and the tests that notice |
| `environments/*.json.gz` | test results on the classic TypeScript 6.0.3 and 4.8.4, tsgo and tsrs |
| `full-suite-shard-*-of-2.log` | the plugin's whole test suite |
| `budget.json`, `adversarial.txt` | programs that try the budget and other limits |
| `tested-tree.txt` | the Git tree of `bd0fe74d3`, which was tested |
| `push.txt` | the push to the pull request's branch |

`adversarial.txt` finds no wrong result at `bd0fe74d3` among its 74 cases. The
probes of the report do (Section 14.8): the two sets contain different programs.
