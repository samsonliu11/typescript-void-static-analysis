# Licenses

The text, figures, data and scripts of this repository are by Samson Liu and
are released under the MIT license ([LICENSE](LICENSE)), except for the
material listed here, which keeps its own license or belongs to its authors.

| Material | Where | Copyright and license |
| --- | --- | --- |
| typescript-eslint test files | `experiments/datasets/*.test.ts` | typescript-eslint and other contributors, MIT |
| typescript-eslint source excerpts and patches | `experiments/regression/**/*.patch`, `evidence/implementation/post-review.patch`, `report/latex/generated/excerpt-*.ts`, listings in the report | typescript-eslint and other contributors, MIT; the excerpts come from the author's contribution to that project |
| Report template | `report/latex/technicalReport.tex`, `report/latex/technicalReportStyle.tex` | Northern Robotics Laboratory, MIT; changes are listed at the top of `technicalReportStyle.tex` |
| `latexGoodPractices` preamble (submodule of the template) | `report/latex/latexGoodPractices/` | MIT |
| Issues, pull requests, comments and reviews saved from GitHub | `evidence/github/` | their authors; kept as evidence, with names and links; `evidence/README.md` lists the few redactions |
| Logs of the typescript-eslint CI workflow | `evidence/github/raw/ci-logs/`, `evidence/github/raw/post-review-2026-12-23/ci-logs/`, `evidence/github/raw/head-cbd1deb0a-2026-12-25/ci-logs/` | output of that project's public workflow runs |
| Noto Serif CJK and Noto Sans CJK, embedded as subsets | `report/technical-report.zh-*.pdf`, `figures/generated/zh-*/*.pdf` | Adobe, SIL Open Font License 1.1; the font files are not in the repository |
| Bibliographic metadata | `references/doi/` | from the DOI registration agencies' public API |

No package that the experiments use is redistributed here. TypeScript, tsgo and
tsrs are licensed under Apache-2.0; ESLint, vitest, Node.js and
typescript-eslint under MIT. Table 33 of the report lists the versions.

The use of a template or of saved public material does not imply that the
Northern Robotics Laboratory, Université Laval, typescript-eslint, Microsoft
or the University of Alberta endorses this report.

## typescript-eslint

```text
MIT License

Copyright (c) 2019 typescript-eslint and other contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## NorLab technical report template

Source: <https://github.com/norlab-ulaval/template-technicalReport>, commit
`44052b8b261759cbc19d536acdb0114f7a4c0a34`.

```text
MIT License

Copyright (c) 2018 Northern Robotics Laboratory

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## latexGoodPractices

Submodule of the template, commit `181a47e2dc13813148453dd086fe345458ad3221`.
Its license file names no copyright holder after the year.

```text
MIT License

Copyright (c) 2017 

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
